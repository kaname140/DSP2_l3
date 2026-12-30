from pathlib import Path
import subprocess
import tempfile
from urllib.request import urlopen
import soundfile as sf

MEDIA = Path(__file__).resolve().parent / 'media'
MODEL = MEDIA / 'gesture_recognizer.task'
URL = ('https://storage.googleapis.com/mediapipe-models/gesture_recognizer/'
       'gesture_recognizer/float16/1/gesture_recognizer.task')
WORDS = dict(start='じゃんけん、ぽん！', draw='あいこでしょ！',
             win='あなたの勝ち！', lose='あなたの負け！')


def voices():
    MEDIA.mkdir(exist_ok=True)
    clips = {}
    with tempfile.TemporaryDirectory(dir=MEDIA) as tmp:
        raw = Path(tmp) / 'speech.aiff'
        for key, phrase in WORDS.items():
            path = MEDIA / (key + '.wav')
            if not path.exists():
                subprocess.run(['say', '-v', 'Kyoko', '-o', str(raw), phrase],
                               check=True, timeout=15)
                audio, rate = sf.read(raw)
                if not len(audio) or not audio.any():
                    raise ValueError('音声を生成できませんでした')
                wav = Path(tmp) / path.name
                sf.write(wav, audio, rate, subtype='PCM_16')
                wav.replace(path)
                raw.unlink()
            clips[key] = sf.read(path, dtype='float32')
    return clips


def recognizer():
    import mediapipe as mp
    MEDIA.mkdir(exist_ok=True)
    if not MODEL.exists():
        print('認識モデルを取得中…', flush=True)
        with urlopen(URL, timeout=30) as response:
            data = response.read()
        if b'PK' not in data[:8]:
            raise ValueError('モデルの取得に失敗しました')
        temp = MODEL.with_suffix('.part')
        temp.write_bytes(data)
        temp.replace(MODEL)
    vision = mp.tasks.vision
    opts = vision.GestureRecognizerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(MODEL)))
    return vision.GestureRecognizer.create_from_options(opts)


def recognize(model, frame):
    import mediapipe as mp
    import cv2
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = model.recognize(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    if result.gestures and result.gestures[0]:
        top = result.gestures[0][0]
        if top.score >= .65:
            return {'Closed_Fist': 0, 'Victory': 1, 'Open_Palm': 2}.get(top.category_name)
