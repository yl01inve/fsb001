#!/usr/bin/env python3
"""Headless libretro front end used for automated testing.

    from emu import Emu
    e = Emu('mesen_libretro.so', 'FCSF001.nes'); e.run(120); e.shot().save('a.png')
"""
import ctypes as C
import os
import numpy as np
from PIL import Image

BUTTONS = {'B': 0, 'SELECT': 2, 'START': 3, 'UP': 4, 'DOWN': 5, 'LEFT': 6, 'RIGHT': 7, 'A': 8}


class GameInfo(C.Structure):
    _fields_ = [('path', C.c_char_p), ('data', C.c_void_p), ('size', C.c_size_t), ('meta', C.c_char_p)]


class Variable(C.Structure):
    _fields_ = [('key', C.c_char_p), ('value', C.c_char_p)]


class Emu:
    _live = None             # a libretro core supports one instance per process

    def __init__(self, core, rom):
        if Emu._live is not None:
            Emu._live.lib.retro_unload_game()
            Emu._live.lib.retro_deinit()
        Emu._live = self
        self.lib = lib = C.CDLL(os.path.abspath(core))
        self.pads = [set(), set()]
        self.frame = None
        self.fmt = 0
        self.audio = []
        self.record = False
        self.nframe = 0
        self._dir = os.path.dirname(os.path.abspath(rom)).encode()
        ENV = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
        VIDEO = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
        AUDIO = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
        BATCH = C.CFUNCTYPE(C.c_size_t, C.POINTER(C.c_int16), C.c_size_t)
        POLL = C.CFUNCTYPE(None)
        STATE = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)

        def env(cmd, data):
            if cmd == 10:       # pixel format
                self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
                return True
            if cmd in (9, 31):  # system / save directory
                C.cast(data, C.POINTER(C.c_char_p))[0] = self._dir
                return True
            if cmd == 15:       # core variable: use defaults
                return False
            return False

        def video(data, w, h, pitch):
            if not data:
                return
            raw = C.string_at(data, pitch * h)
            if self.fmt == 1:
                a = np.frombuffer(raw, np.uint8).reshape(h, pitch // 4, 4)[:, :w]
                self.frame = a[..., [2, 1, 0]].copy()
            else:
                a = np.frombuffer(raw, np.uint16).reshape(h, pitch // 2)[:, :w]
                if self.fmt == 2:
                    r, g, b = (a >> 11) << 3, ((a >> 5) & 63) << 2, (a & 31) << 3
                else:
                    r, g, b = ((a >> 10) & 31) << 3, ((a >> 5) & 31) << 3, (a & 31) << 3
                self.frame = np.stack([r, g, b], -1).astype(np.uint8)

        def batch(data, n):
            if self.record:
                self.audio.append(np.ctypeslib.as_array(data, (n * 2,)).copy())
            return n

        def state(port, device, index, ident):
            if port > 1:
                return 0
            held = self.pads[port]
            if ident == 256:
                return sum(1 << BUTTONS[b] for b in held)
            return int(any(BUTTONS[b] == ident for b in held))

        self._cb = (ENV(env), VIDEO(video), AUDIO(lambda l, r: None), BATCH(batch), POLL(lambda: None), STATE(state))
        lib.retro_set_environment(self._cb[0])
        lib.retro_init()                 # Mesen wants init before the other callbacks
        lib.retro_set_video_refresh(self._cb[1])
        lib.retro_set_audio_sample(self._cb[2])
        lib.retro_set_audio_sample_batch(self._cb[3])
        lib.retro_set_input_poll(self._cb[4])
        lib.retro_set_input_state(self._cb[5])
        self._rom = open(rom, 'rb').read()
        self._buf = C.create_string_buffer(self._rom, len(self._rom))
        info = GameInfo(os.path.abspath(rom).encode(), C.cast(self._buf, C.c_void_p), len(self._rom), None)
        lib.retro_load_game.restype = C.c_bool
        assert lib.retro_load_game(C.byref(info)), 'load failed'
        lib.retro_get_memory_data.restype = C.c_void_p
        lib.retro_get_memory_size.restype = C.c_size_t

    def run(self, n=1, p1=(), p2=()):
        self.pads = [set(p1), set(p2)]
        for _ in range(n):
            self.lib.retro_run()
            self.nframe += 1

    def tap(self, btn, hold=4, after=8, port=0):
        kw = {'p1': [btn]} if port == 0 else {'p2': [btn]}
        self.run(hold, **kw)
        self.run(after)

    def ram(self, kind=2):
        """2 = internal RAM, 0 = battery / PRG RAM"""
        n = self.lib.retro_get_memory_size(kind)
        p = self.lib.retro_get_memory_data(kind)
        return C.string_at(p, n) if p and n else b''

    def shot(self):
        return Image.fromarray(self.frame)
