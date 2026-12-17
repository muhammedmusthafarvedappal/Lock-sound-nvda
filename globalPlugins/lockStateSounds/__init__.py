# NVDA global plugin: Lock State Sounds
# Automatically announces lock-key state transitions with six distinct tones.
#
# No keyboard gestures are registered. The plugin polls the Windows toggle
# state and only plays a sound when a state changes.

import os
import ctypes

import core
import nvwave
import globalPluginHandler

try:
    import addonHandler
    addonHandler.initTranslation()
except Exception:
    pass


_VK_CAPITAL = 0x14
_VK_NUMLOCK = 0x90
_VK_SCROLL = 0x91
_POLL_INTERVAL_MS = 120


class GlobalPlugin(globalPluginHandler.GlobalPlugin):

    def __init__(self):
        super(GlobalPlugin, self).__init__()
        self._user32 = ctypes.windll.user32
        self._soundsDir = os.path.join(os.path.dirname(__file__), "sounds")
        self._lastStates = self._readStates()
        self._timer = None
        self._schedulePoll()

    def terminate(self):
        if self._timer is not None:
            try:
                self._timer.Stop()
            except Exception:
                pass
            self._timer = None
        super(GlobalPlugin, self).terminate()

    def _isToggled(self, virtualKey):
        # The low-order bit of GetKeyState is the toggle state.
        return bool(self._user32.GetKeyState(virtualKey) & 1)

    def _readStates(self):
        return {
            "caps": self._isToggled(_VK_CAPITAL),
            "num": self._isToggled(_VK_NUMLOCK),
            "scroll": self._isToggled(_VK_SCROLL),
        }

    def _schedulePoll(self):
        self._timer = core.callLater(_POLL_INTERVAL_MS, self._poll)

    def _poll(self):
        try:
            current = self._readStates()
            previous = self._lastStates

            if current["caps"] != previous["caps"]:
                if current["caps"]:
                    self.playCapsLockOn()
                else:
                    self.playCapsLockOff()

            if current["num"] != previous["num"]:
                if current["num"]:
                    self.playNumLockOn()
                else:
                    self.playNumLockOff()

            if current["scroll"] != previous["scroll"]:
                if current["scroll"]:
                    self.playScrollLockOn()
                else:
                    self.playScrollLockOff()

            self._lastStates = current
        except Exception:
            # Keep the polling loop alive if an audio or API call fails.
            pass
        finally:
            self._schedulePoll()

    def _playSound(self, filename):
        path = os.path.join(self._soundsDir, filename)
        if os.path.isfile(path):
            nvwave.playWaveFile(path)

    # Dedicated sound functions: one for each of the six state transitions.

    def playCapsLockOn(self):
        self._playSound("caps_lock_on.wav")

    def playCapsLockOff(self):
        self._playSound("caps_lock_off.wav")

    def playNumLockOn(self):
        self._playSound("num_lock_on.wav")

    def playNumLockOff(self):
        self._playSound("num_lock_off.wav")

    def playScrollLockOn(self):
        self._playSound("scroll_lock_on.wav")

    def playScrollLockOff(self):
        self._playSound("scroll_lock_off.wav")
