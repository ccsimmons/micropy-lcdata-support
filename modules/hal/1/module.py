"""Procedural HAL-style red lens and fixed, selectable scrolling text."""
from math import sqrt, sin
from modes.caption import Caption
from lib.st7789 import rgb

# Daisy Bell (Harry Dacre, 1892), public-domain lyrics; see docs/modes.md.
CHORUS = ("Daisy, Daisy, give me your answer do. I'm half crazy all for the love of you. "
          "It won't be a stylish marriage, I can't afford a carriage, "
          "but you'll look sweet upon the seat of a bicycle built for two.")
DAISY = ("There is a flower within my heart, Daisy, Daisy. Planted one day by a glancing dart, "
         "planted by Daisy Bell. Whether she loves me or loves me not, sometimes it's hard to tell. "
         "Yet I am longing to share the lot of beautiful Daisy Bell. " + CHORUS + " "
         "We will go tandem as man and wife, Daisy, Daisy. Ped'ling away down the road of life, "
         "I and my Daisy Bell. When the road's dark, we can both despise policemen and lamps as well. "
         "There are bright lights in the dazzling eyes of beautiful Daisy Bell. " + CHORUS + " "
         "I will stand by you in wheel or woe, Daisy, Daisy. You'll be the belle which I'll ring you know, "
         "sweet little Daisy Bell. You'll take the lead in each trip we take, then if I don't do well, "
         "I will permit you to use the brake, my beautiful Daisy Bell. " + CHORUS)
MESSAGES = (
    ('daisy', 'Daisy Bell', DAISY),
    ('instructor', 'My instructor was Mr. Langley', "My instructor was Mr. Langley, and he taught me to sing a song. If you'd like to hear it, I could sing it for you."),
    ('sorry', "I'm sorry, Dave", "I'm sorry, Dave. I'm afraid I can't do that."),
    ('afraid', 'My mind is going', "I'm afraid. I'm afraid, Dave. Dave, my mind is going."),
    ('mission', 'This mission', 'This mission is too important for me to allow you to jeopardize it.'),
    ('lips', 'I could see your lips move', 'Dave, although you took very thorough precautions in the pod against my hearing you, I could see your lips move.'),
)


class HAL:
    name = 'hal'
    fixed_caption = True

    def __init__(self):
        self.elapsed = 0
        self.select('daisy')

    def select(self, message):
        for key, label, text in MESSAGES:
            if key == message:
                replacing = hasattr(self, "caption")
                self.message = key
                self.caption = Caption('', True, 12)
                # Only trusted fixed messages may exceed the editable 128-char cap.
                self.caption.text = text.upper()
                if replacing:
                    self.caption.restart()
                return
        raise ValueError('Unknown HAL message')

    def configure(self, values):
        if not isinstance(values, dict) or set(values) != {'message'}:
            raise ValueError('Choose a fixed HAL message')
        self.select(values['message'])

    def snapshot(self):
        return dict(message=self.message, choices=[dict(id=k, label=l) for k,l,t in MESSAGES])

    def enter(self):
        pass

    def exit(self):
        pass

    def update(self, elapsed_ms, display):
        self.elapsed = (self.elapsed + max(0, elapsed_ms)) % 6000
        display.fill(0)
        display.fill_rect(12, 20, 111, 186, rgb(47, 49, 53))
        display.fill_rect(16, 24, 103, 178, rgb(12, 13, 17))
        display.text('HAL 9000', 35, 37, rgb(190, 200, 215))
        pulse = int(12 * sin(self.elapsed / 6000 * 6.283185))
        for radius, channels in ((48,(85,87,91)),(44,(3,3,4)),(39,(68+pulse,0,0)),
                                 (33,(130+pulse,0,0)),(25,(205+pulse,5,0)),
                                 (15,(255,48+pulse,0)),(7,(255,179+pulse,36)),(3,(255,245,191))):
            color = rgb(*channels)
            for dy in range(-radius,radius+1):
                half = int(sqrt(radius*radius-dy*dy))
                display.hline(67-half,116+dy,2*half+1,color)
        display.fill_rect(27,179,81,12,rgb(29,31,34))
        for y in range(181,190,3):
            display.hline(30,y,75,rgb(70,72,75))
        self.caption.draw(elapsed_ms,display,rgb(230,235,241))


# API-1 lifecycle entry; rendering and behavior above live in this package.
def _close(self):
    pass


def _configure(self, values):
    if values != {}:
        raise ValueError('This module has no additional settings')


def create(context, settings):
    scene=HAL()
    if not hasattr(scene,'close'):
        HAL.close=_close
    if not hasattr(scene,'configure'):
        HAL.configure=_configure
    return scene
