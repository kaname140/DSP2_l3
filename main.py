import argparse
import random
from time import monotonic
from contextlib import ExitStack

import cv2
from game import Tower, Hold
from view import draw, TRAVEL
from media_setup import MEDIA, WORDS, voices, recognizer, recognize

TITLE = 'JANKEN TOWER'


def load_sounds():
    from AppKit import NSSound

    # Keep the WAVs in memory. Core Audio handles playback independently of
    # the camera loop, without Python callbacks on the audio thread.
    sounds = {}
    if any(not (MEDIA / f"{key}.wav").exists() for key in WORDS):
        voices()
    for name in WORDS:
        path = MEDIA / f'{name}.wav'
        sound = NSSound.alloc().initWithContentsOfFile_byReference_(str(path), False)
        if sound is None or sound.duration() <= 0:
            raise RuntimeError(f'音声を読み込めません: {path}')
        sounds[name] = sound
    return sounds


def run(demo):
    tower = Tower()
    hold = Hold()
    phase = 'ready'
    cam = hand = cpu = None
    progress = delta = 0
    since = monotonic()
    deadline = 0
    with ExitStack() as stack:
        if not demo:
            clips = load_sounds()
            model = stack.enter_context(recognizer())
            camera = cv2.VideoCapture(0)
            stack.callback(camera.release)
            for sound in clips.values():
                stack.callback(sound.stop)
            if not camera.isOpened():
                raise RuntimeError('カメラのアクセス許可を確認してください')
        cv2.namedWindow(TITLE, cv2.WINDOW_AUTOSIZE)
        stack.callback(cv2.destroyAllWindows)
        cv2.imshow(TITLE, draw(tower,phase,None,None,None,0,0,0,demo))

        def cue(event):
            if demo:
                return monotonic() + .9
            sound = clips[event]
            sound.stop()
            sound.setCurrentTime_(0.0)
            if not sound.play():
                print(f'音声を再生できません: {event}', flush=True)
            return monotonic() + sound.duration()

        while True:
            key = cv2.waitKey(20) & 255
            if key == 27 or cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE)<1:
                break
            if key == 32 and phase in ('ready','win','lose') and monotonic()>=deadline:
                phase, since = 'start', monotonic()
                deadline = cue(phase)
                hand = cpu = None
                progress = delta = 0
            if phase not in ('win','lose','draw') and not demo:
                ok, frame = camera.read()
                if not ok:
                    raise RuntimeError('カメラから映像を取得できません')
                cam = cv2.flip(frame,1)
                hand = recognize(model,cam)
            now = monotonic()
            if phase in ('start','draw') and now>=deadline:
                phase, since = 'choose', now
                hold = Hold()
                hand = cpu = None
                progress = 0
            if phase=='choose':
                if demo and key in (49,50,51):
                    hand = key - 49
                progress = hold.update(hand,now)
                if progress>=1:
                    cpu = random.randrange(3)
                    old = tower.floor
                    phase = tower.play(hand,cpu)
                    delta = tower.floor-old
                    since = now
                    deadline = max(cue(phase),now+(1.2 if phase=="draw" else TRAVEL))
            image = draw(tower,phase,cam,hand,cpu,progress,now-since,delta,demo)
            cv2.imshow(TITLE,image)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--demo',action='store_true')
    run(parser.parse_args().demo)
