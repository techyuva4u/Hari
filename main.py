"""
South India FM Radio — Android App
Built with Kivy + python-for-android
Stream URLs: AIR CDN + verified aggregators
"""

import os, json, threading, math, time
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.properties import StringProperty, BooleanProperty, NumericProperty, ListProperty

# ── Try import MediaPlayer (Android) or fallback ──────────────
try:
    from android.runnable import run_on_ui_thread
    from jnius import autoclass
    MediaPlayer = autoclass('android.media.MediaPlayer')
    AudioManager = autoclass('android.media.AudioManager')
    ANDROID = True
except Exception:
    ANDROID = False

# ── Fallback: try vlc for desktop testing ─────────────────────
try:
    import vlc as _vlc
    VLC = True
except Exception:
    VLC = False

# ─────────────────────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────────────────────
BG      = (0.04, 0.04, 0.08, 1)
PANEL   = (0.07, 0.07, 0.12, 1)
CARD    = (0.10, 0.10, 0.18, 1)
ACCENT  = (0.0,  0.83, 1.0,  1)   # cyan
ACCENT2 = (1.0,  0.42, 0.21, 1)   # orange
GREEN   = (0.0,  1.0,  0.53, 1)
RED     = (1.0,  0.27, 0.33, 1)
MUTED   = (0.23, 0.23, 0.36, 1)
TEXT    = (0.82, 0.82, 0.94, 1)
SUB     = (0.44, 0.44, 0.63, 1)
WHITE   = (1,    1,    1,    1)
YELLOW  = (1.0,  0.85, 0.0,  1)

def hex2rgba(h):
    h=h.lstrip("#"); r,g,b=int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
    return r/255,g/255,b/255,1

# ─────────────────────────────────────────────────────────────
#  STATION DATA  (verified streams)
# ─────────────────────────────────────────────────────────────
STATIONS = {
    "Malayalam": [
        {"name":"AIR Kozhikode",          "city":"Kozhikode",           "freq":"AIR",   "genre":"News/Classical",  "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio099/playlist.m3u8"},
        {"name":"AIR Kochi",              "city":"Kochi",               "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio056/playlist.m3u8"},
        {"name":"AIR Trivandrum",         "city":"Trivandrum",          "freq":"AIR",   "genre":"News/Classical",  "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio111/playlist.m3u8"},
        {"name":"AIR Thrissur",           "city":"Thrissur",            "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio109/playlist.m3u8"},
        {"name":"AIR Kannur",             "city":"Kannur",              "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio062/playlist.m3u8"},
        {"name":"AIR Palakkad",           "city":"Palakkad",            "freq":"AIR",   "genre":"Classical",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio086/playlist.m3u8"},
        {"name":"AIR Kottayam",           "city":"Kottayam",            "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio068/playlist.m3u8"},
        {"name":"AIR Kollam",             "city":"Kollam",              "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio067/playlist.m3u8"},
        {"name":"AIR Manjeri",            "city":"Manjeri",             "freq":"AIR",   "genre":"Malayalam",       "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio078/playlist.m3u8"},
        {"name":"Radio Mango 91.9",       "city":"Kerala",              "freq":"91.9",  "genre":"Malayalam Hits",  "url":"https://radionode365.com/proxy/radiomango/stream"},
        {"name":"Club FM 94.3",           "city":"Kerala",              "freq":"94.3",  "genre":"Malayalam",       "url":"https://radionode365.com/proxy/clubfm/stream"},
        {"name":"Red FM Kerala",          "city":"Kerala",              "freq":"93.5",  "genre":"Malayalam Hits",  "url":"https://radionode365.com/proxy/redfmkerala/stream"},
        {"name":"Radio Mirchi Kerala",    "city":"Kochi",               "freq":"98.3",  "genre":"Malayalam Hits",  "url":"https://radionode365.com/proxy/radiomirchi983kochi/stream"},
        {"name":"Big FM Kerala",          "city":"Kerala",              "freq":"92.7",  "genre":"Malayalam",       "url":"https://radionode365.com/proxy/bigfmkerala/stream"},
        {"name":"Ananthapuri FM",         "city":"Trivandrum",          "freq":"107.8", "genre":"Classical",       "url":"https://radionode365.com/proxy/ananthapurifm/stream"},
        {"name":"Hit FM 95.0",            "city":"Kerala",              "freq":"95.0",  "genre":"Malayalam Hits",  "url":"https://radionode365.com/proxy/hitfm/stream"},
        {"name":"Mathrubhumi Radio",      "city":"Kerala",              "freq":"WEB",   "genre":"News/Hits",       "url":"https://radionode365.com/proxy/mathrubhumiradio/stream"},
        {"name":"Kairali Radio",          "city":"Kerala",              "freq":"WEB",   "genre":"Malayalam",       "url":"http://s3.voscast.com:10282/;stream.mp3"},
        {"name":"Mappila Pattu FM",       "city":"Kerala",              "freq":"WEB",   "genre":"Mappila Songs",   "url":"http://s9.voscast.com:10372/;stream.mp3"},
        {"name":"Malayalam Devotional",   "city":"Online",              "freq":"WEB",   "genre":"Devotional",      "url":"http://s3.voscast.com:10108/;stream.mp3"},
        {"name":"Kerala Classic Hits",    "city":"Online",              "freq":"WEB",   "genre":"Old Songs",       "url":"http://s4.voscast.com:9524/;stream.mp3"},
        {"name":"Radio Tirur",            "city":"Tirur",               "freq":"90.4",  "genre":"Local/Malayalam", "url":"http://s4.voscast.com:9502/;stream.mp3"},
    ],
    "Tamil": [
        {"name":"AIR Chennai Rainbow",    "city":"Chennai",             "freq":"101.4", "genre":"Classical/News",  "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio012/playlist.m3u8"},
        {"name":"AIR Chennai Vividh",     "city":"Chennai",             "freq":"100.1", "genre":"Film Songs",      "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio013/playlist.m3u8"},
        {"name":"AIR Madurai",            "city":"Madurai",             "freq":"AIR",   "genre":"Tamil/Classical", "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio080/playlist.m3u8"},
        {"name":"AIR Trichy",             "city":"Trichy",              "freq":"AIR",   "genre":"Tamil/Classical", "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio112/playlist.m3u8"},
        {"name":"AIR Coimbatore",         "city":"Coimbatore",          "freq":"AIR",   "genre":"Tamil",           "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio022/playlist.m3u8"},
        {"name":"AIR Salem",              "city":"Salem",               "freq":"AIR",   "genre":"Tamil",           "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio098/playlist.m3u8"},
        {"name":"AIR Tirunelveli",        "city":"Tirunelveli",         "freq":"AIR",   "genre":"Tamil",           "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio110/playlist.m3u8"},
        {"name":"Hello FM 106.4",         "city":"Chennai",             "freq":"106.4", "genre":"Tamil Hits",      "url":"http://163.172.158.94:8048/;stream.mp3"},
        {"name":"Radio Mirchi 98.3",      "city":"Chennai",             "freq":"98.3",  "genre":"Tamil Hits",      "url":"http://163.172.158.94:8052/;stream.mp3"},
        {"name":"Big FM 92.7",            "city":"Chennai",             "freq":"92.7",  "genre":"Tamil/Hindi",     "url":"http://163.172.158.94:8062/;stream.mp3"},
        {"name":"Radio City 91.1",        "city":"Chennai",             "freq":"91.1",  "genre":"Tamil Hits",      "url":"http://163.172.158.94:8064/;stream.mp3"},
        {"name":"Suryan FM 93.5",         "city":"Chennai",             "freq":"93.5",  "genre":"Tamil Hits",      "url":"http://104.238.193.114:7077/;stream.mp3"},
        {"name":"Red FM Chennai",         "city":"Chennai",             "freq":"93.5",  "genre":"Tamil Hits",      "url":"https://radionode365.com/proxy/redfmchennai/stream"},
        {"name":"Sooriyan FM 101.1",      "city":"Chennai",             "freq":"101.1", "genre":"Tamil Hits",      "url":"https://radionode365.com/proxy/sooryanfm/stream"},
        {"name":"Kuyil FM 91.9",          "city":"Madurai",             "freq":"91.9",  "genre":"Tamil Folk",      "url":"http://s3.voscast.com:9948/;stream.mp3"},
        {"name":"Tamilisai FM",           "city":"UK/Global",           "freq":"WEB",   "genre":"Tamil",           "url":"http://185.193.112.155:18244/;stream.mp3"},
        {"name":"Siragugal Radio",        "city":"Online",              "freq":"WEB",   "genre":"Tamil Hits",      "url":"http://149.56.147.197:8792/stream"},
        {"name":"Tamil Kuthu FM",         "city":"Online",              "freq":"WEB",   "genre":"Dance/Kuthu",     "url":"http://s3.voscast.com:10124/;stream.mp3"},
        {"name":"Tamil Devotional",       "city":"Online",              "freq":"WEB",   "genre":"Devotional",      "url":"http://s3.voscast.com:9952/;stream.mp3"},
        {"name":"Carnatic Classical FM",  "city":"Online",              "freq":"WEB",   "genre":"Carnatic",        "url":"http://s3.voscast.com:9776/;stream.mp3"},
        {"name":"Tamil Old Hits",         "city":"Online",              "freq":"WEB",   "genre":"Old Songs",       "url":"http://s4.voscast.com:9510/;stream.mp3"},
    ],
    "Karnataka": [
        {"name":"AIR Bangalore",          "city":"Bangalore",           "freq":"100.1", "genre":"Hindi Classics",  "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio040/playlist.m3u8"},
        {"name":"AIR Mysuru",             "city":"Mysuru",              "freq":"AIR",   "genre":"Kannada",         "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio123/playlist.m3u8"},
        {"name":"Radio Mirchi Blr",       "city":"Bangalore",           "freq":"98.3",  "genre":"Kannada/Hindi",   "url":"https://radionode365.com/proxy/radiomirchi983blr/stream"},
        {"name":"Big FM Bangalore",       "city":"Bangalore",           "freq":"92.7",  "genre":"Kannada",         "url":"https://radionode365.com/proxy/bigfmblr/stream"},
        {"name":"Radio Indigo 91.9",      "city":"Bangalore",           "freq":"91.9",  "genre":"English",         "url":"https://radionode365.com/proxy/radioindigo/stream"},
        {"name":"Red FM Bangalore",       "city":"Bangalore",           "freq":"93.5",  "genre":"Kannada/Hindi",   "url":"https://radionode365.com/proxy/redfmblr/stream"},
    ],
    "AP & Telangana": [
        {"name":"AIR Hyderabad",          "city":"Hyderabad",           "freq":"100.3", "genre":"Telugu/News",     "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio051/playlist.m3u8"},
        {"name":"Radio Mirchi Hyd",       "city":"Hyderabad",           "freq":"98.3",  "genre":"Telugu Hits",     "url":"https://radionode365.com/proxy/radiomirchi983hyd/stream"},
        {"name":"Big FM Hyderabad",       "city":"Hyderabad",           "freq":"92.7",  "genre":"Telugu Hits",     "url":"https://radionode365.com/proxy/bigfmhyd/stream"},
        {"name":"Red FM Hyderabad",       "city":"Hyderabad",           "freq":"93.5",  "genre":"Telugu",          "url":"https://radionode365.com/proxy/redfmhyd/stream"},
    ],
    "Pan India": [
        {"name":"AIR National",           "city":"Delhi",               "freq":"AIR",   "genre":"Hindi/Classical", "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio001/playlist.m3u8"},
        {"name":"Vividh Bharati",         "city":"Mumbai",              "freq":"100.1", "genre":"Hindi Film Songs","url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio048/playlist.m3u8"},
        {"name":"AIR FM Rainbow Delhi",   "city":"Delhi",               "freq":"102.6", "genre":"English/Hindi",   "url":"https://air.pc.cdn.bitgravity.com/air/live/pbaudio029/playlist.m3u8"},
    ],
}

CUSTOM_FILE = "custom_stations.json"

# ─────────────────────────────────────────────────────────────
#  AUDIO PLAYER WRAPPER
# ─────────────────────────────────────────────────────────────
class AudioPlayer:
    def __init__(self):
        self._mp = None
        self._vlc_inst = None
        self._vlc_player = None
        if ANDROID:
            self._mp = MediaPlayer()
        elif VLC:
            self._vlc_inst = _vlc.Instance("--no-xlib","--quiet","--network-caching=3000")
            self._vlc_player = self._vlc_inst.media_player_new()

    def play(self, url):
        self.stop()
        if ANDROID:
            try:
                self._mp = MediaPlayer()
                self._mp.setAudioStreamType(AudioManager.STREAM_MUSIC)
                self._mp.setDataSource(url)
                self._mp.prepareAsync()
                self._mp.setOnPreparedListener(lambda mp: mp.start())
            except Exception as e:
                print(f"Android play error: {e}")
        elif VLC and self._vlc_player:
            media = self._vlc_inst.media_new(url)
            self._vlc_player.set_media(media)
            self._vlc_player.play()

    def stop(self):
        if ANDROID and self._mp:
            try:
                self._mp.stop(); self._mp.reset()
            except Exception: pass
        elif VLC and self._vlc_player:
            try: self._vlc_player.stop()
            except Exception: pass

    def set_volume(self, vol):  # 0-100
        if VLC and self._vlc_player:
            try: self._vlc_player.audio_set_volume(int(vol))
            except Exception: pass

    def release(self):
        self.stop()
        if ANDROID and self._mp:
            try: self._mp.release()
            except Exception: pass
        if VLC and self._vlc_player:
            try: self._vlc_player.release()
            except Exception: pass

# ─────────────────────────────────────────────────────────────
#  CUSTOM WIDGET HELPERS
# ─────────────────────────────────────────────────────────────
class FlatButton(Button):
    def __init__(self, bg=CARD, fg=TEXT, radius=12, **kw):
        super().__init__(**kw)
        self.background_normal = ""
        self.background_color  = (0,0,0,0)
        self._bg = bg; self._fg = fg; self._radius = radius
        self.color = fg
        self.bind(pos=self._redraw, size=self._redraw, on_press=self._press, on_release=self._release)
        self._redraw()

    def _redraw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self._bg)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])

    def _press(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(self._bg[0]*1.4, self._bg[1]*1.4, self._bg[2]*1.4, 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])

    def _release(self, *_):
        self._redraw()


class CardBox(BoxLayout):
    def __init__(self, radius=14, color=CARD, **kw):
        super().__init__(**kw)
        self._color = color; self._radius = radius
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self._color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])


class Divider(Widget):
    def __init__(self, **kw):
        super().__init__(size_hint_y=None, height=dp(1), **kw)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.clear()
        with self.canvas:
            Color(*MUTED)
            Rectangle(pos=self.pos, size=self.size)


# ─────────────────────────────────────────────────────────────
#  SPECTRUM VISUALIZER WIDGET
# ─────────────────────────────────────────────────────────────
class SpectrumBar(Widget):
    active = BooleanProperty(False)

    def __init__(self, **kw):
        super().__init__(**kw)
        self._bars = 20
        self._h    = [0.05]*self._bars
        self._ph   = 0.0
        self._anim = None
        self.bind(pos=self._draw, size=self._draw, active=self._on_active)
        self._draw()

    def _on_active(self, *_):
        if self.active:
            self._anim = Clock.schedule_interval(self._animate, 1/30)
        else:
            if self._anim: self._anim.cancel(); self._anim = None
            Clock.schedule_interval(self._decay_once, 1/20)

    def _animate(self, dt):
        self._ph += 0.1
        for i in range(self._bars):
            w  = 0.4*math.sin(self._ph+i*0.5) + 0.2*math.sin(self._ph*2+i) + 0.1*(2*__import__('random').random()-1)
            env= math.exp(-((i-4)**2)/40)*0.6+0.3
            t  = max(0.05, min(1.0, 0.5+w*env))
            self._h[i] += (t-self._h[i])*0.4
        self._draw()

    def _decay_once(self, dt):
        any_high = False
        for i in range(self._bars):
            self._h[i] *= 0.82
            if self._h[i] > 0.01: any_high = True
        self._draw()
        if not any_high:
            return False  # unschedule

    def _draw(self, *_):
        self.canvas.clear()
        W, H = self.width, self.height
        if W < 4 or H < 4: return
        gap = dp(2)
        bw  = (W - gap*(self._bars+1)) / self._bars
        with self.canvas:
            for i in range(self._bars):
                x = self.x + gap + i*(bw+gap)
                bh= self._h[i] * (H-dp(4))
                y = self.y + dp(2)
                frac = self._h[i]
                r = 0.0 + frac*0.0
                g = 0.53 + frac*0.47
                b = 1.0
                Color(r, g, b, 0.9)
                RoundedRectangle(pos=(x, y), size=(bw, bh), radius=[dp(2)])


# ─────────────────────────────────────────────────────────────
#  STATION CARD
# ─────────────────────────────────────────────────────────────
class StationCard(CardBox):
    def __init__(self, station, on_play, **kw):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(72), padding=dp(12), spacing=dp(10),
                         color=CARD, radius=14, **kw)
        self.station = station

        # Left: text info
        info = BoxLayout(orientation="vertical", spacing=dp(2))
        info.add_widget(Label(
            text=station["name"], font_size=sp(14), bold=True,
            color=WHITE, halign="left", valign="middle",
            text_size=(None, None)))
        sub_txt = f"📍 {station['city']}   📡 {station['freq']} MHz   🎵 {station['genre']}"
        info.add_widget(Label(
            text=sub_txt, font_size=sp(10),
            color=SUB, halign="left", valign="middle",
            text_size=(None, None)))
        self.add_widget(info)

        # Right: play button
        play_btn = FlatButton(
            text="▶", font_size=sp(20), bold=True,
            size_hint=(None, None), size=(dp(44), dp(44)),
            bg=ACCENT, fg=BG, radius=22)
        play_btn.bind(on_press=lambda *_: on_play(station))
        self.add_widget(play_btn)


# ─────────────────────────────────────────────────────────────
#  NOW PLAYING BAR (persistent bottom bar)
# ─────────────────────────────────────────────────────────────
class NowPlayingBar(CardBox):
    station_name = StringProperty("Tap a station to play")
    station_sub  = StringProperty("")
    is_playing   = BooleanProperty(False)

    def __init__(self, on_stop, on_open, **kw):
        super().__init__(
            orientation="horizontal",
            size_hint_y=None, height=dp(70),
            padding=(dp(12), dp(8)),
            spacing=dp(10), color=PANEL, radius=0, **kw)

        # Spectrum mini
        self.spectrum = SpectrumBar(size_hint=(None,1), width=dp(48))
        self.add_widget(self.spectrum)

        # Text
        txt_box = BoxLayout(orientation="vertical", spacing=dp(2))
        self.name_lbl = Label(text=self.station_name, font_size=sp(13),
                               bold=True, color=WHITE, halign="left",
                               text_size=(None, None))
        self.sub_lbl  = Label(text=self.station_sub, font_size=sp(10),
                               color=SUB, halign="left", text_size=(None, None))
        txt_box.add_widget(self.name_lbl)
        txt_box.add_widget(self.sub_lbl)
        self.add_widget(txt_box)

        # Stop button
        stop_btn = FlatButton(text="⏹", font_size=sp(18), bg=RED, fg=WHITE,
                               size_hint=(None,None), size=(dp(40),dp(40)), radius=20)
        stop_btn.bind(on_press=lambda *_: on_stop())
        self.add_widget(stop_btn)

        # Expand button
        exp_btn = FlatButton(text="↑", font_size=sp(16), bg=MUTED, fg=TEXT,
                              size_hint=(None,None), size=(dp(36),dp(36)), radius=18)
        exp_btn.bind(on_press=lambda *_: on_open())
        self.add_widget(exp_btn)

        self.bind(station_name=self._sync, is_playing=self._sync_anim)

    def _sync(self, *_):
        self.name_lbl.text = self.station_name
        self.sub_lbl.text  = self.station_sub

    def _sync_anim(self, *_):
        self.spectrum.active = self.is_playing


# ─────────────────────────────────────────────────────────────
#  SCREENS
# ─────────────────────────────────────────────────────────────
class HomeScreen(Screen):
    def __init__(self, app_ref, **kw):
        super().__init__(name="home", **kw)
        self.app = app_ref
        self._build()

    def _build(self):
        root = BoxLayout(orientation="vertical")
        root.canvas.before.add(Color(*BG))
        with root.canvas.before:
            self._bg_rect = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda *_: setattr(self._bg_rect,'pos',root.pos),
                  size=lambda *_: setattr(self._bg_rect,'size',root.size))

        # Header
        hdr = CardBox(orientation="horizontal", size_hint_y=None, height=dp(60),
                      padding=(dp(16),dp(10)), spacing=dp(10), color=PANEL, radius=0)
        hdr.add_widget(Label(text="📻", font_size=sp(26), size_hint=(None,1), width=dp(40)))
        hdr.add_widget(Label(text="South India FM Radio",
                             font_size=sp(17), bold=True, color=ACCENT,
                             halign="left", text_size=(None,None)))
        # Search icon → go to search screen
        srch_btn = FlatButton(text="🔍", font_size=sp(18), bg=CARD, fg=ACCENT,
                               size_hint=(None,1), width=dp(44), radius=10)
        srch_btn.bind(on_press=lambda *_: self.app.goto("search"))
        hdr.add_widget(srch_btn)
        # Manage icon
        mgr_btn = FlatButton(text="⚙", font_size=sp(18), bg=CARD, fg=SUB,
                              size_hint=(None,1), width=dp(44), radius=10)
        mgr_btn.bind(on_press=lambda *_: self.app.goto("manage"))
        hdr.add_widget(mgr_btn)
        root.add_widget(hdr)

        # Category tabs
        self.tab_scroll = ScrollView(size_hint_y=None, height=dp(46),
                                      do_scroll_x=True, do_scroll_y=False)
        self.tab_row = BoxLayout(orientation="horizontal", size_hint_x=None,
                                  spacing=dp(8), padding=(dp(12),dp(6)))
        self.tab_row.bind(minimum_width=self.tab_row.setter("width"))
        self.tab_scroll.add_widget(self.tab_row)
        root.add_widget(self.tab_scroll)

        # Station list
        self.station_scroll = ScrollView()
        self.station_list   = BoxLayout(orientation="vertical", size_hint_y=None,
                                         spacing=dp(8), padding=(dp(10),dp(8)))
        self.station_list.bind(minimum_height=self.station_list.setter("height"))
        self.station_scroll.add_widget(self.station_list)
        root.add_widget(self.station_scroll)

        self.add_widget(root)
        self._build_tabs()
        self._show_category(list(STATIONS.keys())[0])

    def _build_tabs(self):
        self.tab_row.clear_widgets()
        all_cats = list(STATIONS.keys())
        custom   = self.app.load_custom()
        if custom: all_cats.append("Custom")
        for cat in all_cats:
            btn = FlatButton(text=cat, font_size=sp(12),
                              size_hint=(None,1), width=dp(len(cat)*7+24),
                              bg=CARD, fg=TEXT, radius=20)
            btn.bind(on_press=lambda *_, c=cat: self._show_category(c))
            self.tab_row.add_widget(btn)

    def _show_category(self, cat):
        self.station_list.clear_widgets()
        if cat == "Custom":
            items = self.app.load_custom()
        else:
            items = STATIONS.get(cat, [])
        for st in items:
            card = StationCard(st, self.app.play_station)
            self.station_list.add_widget(card)
            self.station_list.add_widget(Divider())


class SearchScreen(Screen):
    def __init__(self, app_ref, **kw):
        super().__init__(name="search", **kw)
        self.app = app_ref
        self._build()

    def _build(self):
        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(*BG); self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda *_: setattr(self._bg,'pos',root.pos),
                  size=lambda *_: setattr(self._bg,'size',root.size))

        hdr = CardBox(orientation="horizontal", size_hint_y=None, height=dp(58),
                      padding=(dp(12),dp(10)), spacing=dp(8), color=PANEL, radius=0)
        back = FlatButton(text="←", font_size=sp(20), bg=CARD, fg=ACCENT,
                           size_hint=(None,1), width=dp(44), radius=10)
        back.bind(on_press=lambda *_: self.app.goto("home"))
        hdr.add_widget(back)
        self.search_input = TextInput(
            hint_text="Search station, city, genre…",
            font_size=sp(14), multiline=False,
            background_color=CARD, foreground_color=TEXT,
            hint_text_color=SUB, cursor_color=ACCENT,
            padding=(dp(10),dp(10)))
        self.search_input.bind(text=self._on_search)
        hdr.add_widget(self.search_input)
        root.add_widget(hdr)

        self.result_scroll = ScrollView()
        self.result_list   = BoxLayout(orientation="vertical", size_hint_y=None,
                                        spacing=dp(8), padding=(dp(10),dp(8)))
        self.result_list.bind(minimum_height=self.result_list.setter("height"))
        self.result_scroll.add_widget(self.result_list)
        root.add_widget(self.result_scroll)
        self.add_widget(root)
        self._show_all()

    def _show_all(self):
        self.result_list.clear_widgets()
        for cat, items in STATIONS.items():
            for st in items:
                self.result_list.add_widget(StationCard(st, self.app.play_station))
                self.result_list.add_widget(Divider())
        for st in self.app.load_custom():
            self.result_list.add_widget(StationCard(st, self.app.play_station))
            self.result_list.add_widget(Divider())

    def _on_search(self, inst, text):
        self.result_list.clear_widgets()
        t = text.lower().strip()
        if not t: self._show_all(); return
        for cat, items in STATIONS.items():
            for st in items:
                if t in st["name"].lower() or t in st["city"].lower() or t in st["genre"].lower():
                    self.result_list.add_widget(StationCard(st, self.app.play_station))
                    self.result_list.add_widget(Divider())
        for st in self.app.load_custom():
            if t in st["name"].lower() or t in st.get("city","").lower() or t in st.get("genre","").lower():
                self.result_list.add_widget(StationCard(st, self.app.play_station))
                self.result_list.add_widget(Divider())


class NowPlayingScreen(Screen):
    def __init__(self, app_ref, **kw):
        super().__init__(name="nowplaying", **kw)
        self.app = app_ref
        self._build()

    def _build(self):
        root = BoxLayout(orientation="vertical", spacing=0)
        with root.canvas.before:
            Color(*BG); self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda *_: setattr(self._bg,'pos',root.pos),
                  size=lambda *_: setattr(self._bg,'size',root.size))

        # Back header
        hdr = CardBox(orientation="horizontal", size_hint_y=None, height=dp(52),
                      padding=(dp(12),dp(8)), color=PANEL, radius=0)
        back = FlatButton(text="←", font_size=sp(20), bg=CARD, fg=ACCENT,
                           size_hint=(None,1), width=dp(44), radius=10)
        back.bind(on_press=lambda *_: self.app.goto("home"))
        hdr.add_widget(back)
        hdr.add_widget(Label(text="Now Playing", font_size=sp(16), bold=True,
                              color=WHITE, halign="center"))
        root.add_widget(hdr)

        # Big station icon area
        icon_box = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(200),
                              padding=dp(20), spacing=dp(10))
        with icon_box.canvas.before:
            Color(*PANEL)
            Rectangle(pos=icon_box.pos, size=icon_box.size)
        icon_box.bind(pos=lambda *_: None, size=lambda *_: None)

        self.icon_lbl = Label(text="📻", font_size=sp(80), size_hint_y=None, height=dp(110))
        icon_box.add_widget(self.icon_lbl)
        self.live_lbl = Label(text="", font_size=sp(12), bold=True, color=RED,
                               size_hint_y=None, height=dp(24))
        icon_box.add_widget(self.live_lbl)
        root.add_widget(icon_box)

        # Spectrum
        spec_box = BoxLayout(size_hint_y=None, height=dp(80), padding=(dp(16),dp(8)))
        self.big_spectrum = SpectrumBar()
        spec_box.add_widget(self.big_spectrum)
        root.add_widget(spec_box)

        # Station info
        info_box = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(6))
        self.np_name  = Label(text="―", font_size=sp(20), bold=True, color=WHITE,
                               halign="center", text_size=(Window.width-dp(40),None))
        self.np_city  = Label(text="",   font_size=sp(13), color=SUB, halign="center")
        self.np_genre = Label(text="",   font_size=sp(12), color=SUB, halign="center")
        self.np_clock = Label(text="00:00:00", font_size=sp(22), bold=True, color=ACCENT,
                               halign="center")
        self.np_status= Label(text="", font_size=sp(11), color=ACCENT2, halign="center")
        info_box.add_widget(self.np_name)
        info_box.add_widget(self.np_city)
        info_box.add_widget(self.np_genre)
        info_box.add_widget(self.np_clock)
        info_box.add_widget(self.np_status)
        root.add_widget(info_box)

        # Controls
        ctrl = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(80),
                          padding=dp(16), spacing=dp(16))
        self.prev_btn = FlatButton(text="⏮", font_size=sp(22), bg=CARD, fg=TEXT, radius=30)
        self.play_btn = FlatButton(text="▶", font_size=sp(28), bg=ACCENT, fg=BG, radius=36)
        self.stop_btn = FlatButton(text="⏹", font_size=sp(22), bg=RED, fg=WHITE, radius=30)
        self.next_btn = FlatButton(text="⏭", font_size=sp(22), bg=CARD, fg=TEXT, radius=30)
        self.prev_btn.bind(on_press=lambda *_: self.app.prev_station())
        self.play_btn.bind(on_press=lambda *_: self.app.replay())
        self.stop_btn.bind(on_press=lambda *_: self.app.stop_station())
        self.next_btn.bind(on_press=lambda *_: self.app.next_station())
        ctrl.add_widget(self.prev_btn)
        ctrl.add_widget(self.play_btn)
        ctrl.add_widget(self.stop_btn)
        ctrl.add_widget(self.next_btn)
        root.add_widget(ctrl)

        # Volume
        vol_box = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52),
                             padding=(dp(16),dp(4)), spacing=dp(10))
        vol_box.add_widget(Label(text="🔈", font_size=sp(18), size_hint=(None,1), width=dp(30)))
        self.vol_slider = Slider(min=0, max=100, value=80, cursor_size=(dp(24),dp(24)))
        self.vol_slider.bind(value=lambda *_: self.app.set_volume(self.vol_slider.value))
        vol_box.add_widget(self.vol_slider)
        vol_box.add_widget(Label(text="🔊", font_size=sp(18), size_hint=(None,1), width=dp(30)))
        root.add_widget(vol_box)

        self.add_widget(root)

    def update(self, station, status="", elapsed=0):
        if station:
            self.np_name.text  = station["name"]
            self.np_city.text  = f"📍 {station['city']}   📡 {station['freq']} MHz"
            self.np_genre.text = f"🎵 {station['genre']}"
        self.np_status.text    = status
        h=elapsed//3600; m=(elapsed%3600)//60; s=elapsed%60
        self.np_clock.text     = f"{h:02d}:{m:02d}:{s:02d}"
        playing = "LIVE" in status or "Playing" in status
        self.live_lbl.text     = "● LIVE" if playing else ""
        self.big_spectrum.active = playing


class ManageScreen(Screen):
    def __init__(self, app_ref, **kw):
        super().__init__(name="manage", **kw)
        self.app = app_ref
        self._build()

    def _build(self):
        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(*BG); self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda *_: setattr(self._bg,'pos',root.pos),
                  size=lambda *_: setattr(self._bg,'size',root.size))

        hdr = CardBox(orientation="horizontal", size_hint_y=None, height=dp(58),
                      padding=(dp(12),dp(10)), spacing=dp(8), color=PANEL, radius=0)
        back = FlatButton(text="←", font_size=sp(20), bg=CARD, fg=ACCENT,
                           size_hint=(None,1), width=dp(44), radius=10)
        back.bind(on_press=lambda *_: self.app.goto("home"))
        hdr.add_widget(back)
        hdr.add_widget(Label(text="⚙  Manage Custom Stations",
                              font_size=sp(15), bold=True, color=ACCENT))
        root.add_widget(hdr)

        scroll = ScrollView()
        inner  = BoxLayout(orientation="vertical", size_hint_y=None,
                            padding=dp(14), spacing=dp(10))
        inner.bind(minimum_height=inner.setter("height"))

        # Add form card
        form = CardBox(orientation="vertical", padding=dp(14), spacing=dp(8),
                       color=CARD, radius=14, size_hint_y=None, height=dp(340))
        form.add_widget(Label(text="ADD STATION", font_size=sp(12), bold=True,
                               color=ACCENT, halign="left", size_hint_y=None, height=dp(24)))

        def field(hint):
            ti = TextInput(hint_text=hint, font_size=sp(13), multiline=False,
                           size_hint_y=None, height=dp(42),
                           background_color=BG, foreground_color=TEXT,
                           hint_text_color=SUB, cursor_color=ACCENT,
                           padding=(dp(10),dp(10)))
            return ti

        self.f_name  = field("Station Name *")
        self.f_city  = field("City")
        self.f_freq  = field("Frequency (e.g. 91.9 or AIR or WEB)")
        self.f_genre = field("Genre (e.g. Malayalam Hits)")
        self.f_url   = field("Stream URL * (http://...)")
        self.f_url.size_hint_y = None; self.f_url.height = dp(48)

        for w in [self.f_name,self.f_city,self.f_freq,self.f_genre,self.f_url]:
            form.add_widget(w)

        add_btn = FlatButton(text="＋  Add Station", font_size=sp(14), bold=True,
                              bg=ACCENT, fg=BG, radius=10,
                              size_hint_y=None, height=dp(46))
        add_btn.bind(on_press=self._add)
        form.add_widget(add_btn)
        inner.add_widget(form)

        # Custom list
        inner.add_widget(Label(text="Saved Custom Stations", font_size=sp(13),
                                bold=True, color=ACCENT, halign="left",
                                size_hint_y=None, height=dp(30)))
        self.custom_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        self.custom_box.bind(minimum_height=self.custom_box.setter("height"))
        inner.add_widget(self.custom_box)
        scroll.add_widget(inner); root.add_widget(scroll)
        self.add_widget(root)
        self._refresh()

    def _add(self, *_):
        name  = self.f_name.text.strip()
        url   = self.f_url.text.strip()
        if not name or not url:
            self._toast("Name and URL are required"); return
        st = {"name":name,"city":self.f_city.text.strip(),
              "freq":self.f_freq.text.strip(),"genre":self.f_genre.text.strip(),"url":url}
        customs = self.app.load_custom(); customs.append(st); self.app.save_custom(customs)
        for f in [self.f_name,self.f_city,self.f_freq,self.f_genre,self.f_url]: f.text=""
        self._refresh(); self._toast(f"'{name}' added!")

    def _delete(self, name):
        customs = [s for s in self.app.load_custom() if s["name"] != name]
        self.app.save_custom(customs); self._refresh()

    def _refresh(self):
        self.custom_box.clear_widgets()
        customs = self.app.load_custom()
        if not customs:
            self.custom_box.add_widget(
                Label(text="No custom stations yet.", font_size=sp(12), color=SUB,
                      size_hint_y=None, height=dp(40))); return
        for st in customs:
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(60),
                             spacing=dp(8))
            info = BoxLayout(orientation="vertical")
            info.add_widget(Label(text=st["name"], font_size=sp(13), bold=True,
                                   color=WHITE, halign="left", text_size=(None,None)))
            info.add_widget(Label(text=st.get("url","")[:50]+"…" if len(st.get("url",""))>50 else st.get("url",""),
                                   font_size=sp(9), color=SUB, halign="left", text_size=(None,None)))
            row.add_widget(info)
            play_btn = FlatButton(text="▶", font_size=sp(16), bg=ACCENT, fg=BG,
                                   size_hint=(None,1), width=dp(40), radius=20)
            play_btn.bind(on_press=lambda *_, s=st: self.app.play_station(s))
            del_btn  = FlatButton(text="🗑", font_size=sp(16), bg=RED, fg=WHITE,
                                   size_hint=(None,1), width=dp(40), radius=20)
            del_btn.bind(on_press=lambda *_, n=st["name"]: self._delete(n))
            row.add_widget(play_btn); row.add_widget(del_btn)
            self.custom_box.add_widget(row)
            self.custom_box.add_widget(Divider())

    def _toast(self, msg):
        popup = Popup(title="", content=Label(text=msg, color=WHITE, font_size=sp(13)),
                      size_hint=(0.7,None), height=dp(100), auto_dismiss=True)
        popup.open(); Clock.schedule_once(lambda _: popup.dismiss(), 2)


# ─────────────────────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────────────────────
class SouthIndiaFMApp(App):
    def build(self):
        Window.clearcolor = BG
        self.audio       = AudioPlayer()
        self.current_st  = None
        self.is_playing  = False
        self.elapsed     = 0
        self._flat       = [s for lst in STATIONS.values() for s in lst]
        self._clock      = None

        # Screen manager
        self.sm = ScreenManager(transition=SlideTransition())
        self.home_sc  = HomeScreen(self)
        self.search_sc= SearchScreen(self)
        self.np_sc    = NowPlayingScreen(self)
        self.mgr_sc   = ManageScreen(self)
        self.sm.add_widget(self.home_sc)
        self.sm.add_widget(self.search_sc)
        self.sm.add_widget(self.np_sc)
        self.sm.add_widget(self.mgr_sc)

        # Root layout
        root = BoxLayout(orientation="vertical")
        root.add_widget(self.sm)

        # Now Playing persistent bar
        self.np_bar = NowPlayingBar(
            on_stop=self.stop_station,
            on_open=lambda: self.goto("nowplaying"))
        root.add_widget(self.np_bar)

        return root

    # ── navigation ────────────────────────────────────────────
    def goto(self, name):
        self.sm.current = name

    # ── custom stations ───────────────────────────────────────
    def load_custom(self):
        if os.path.exists(CUSTOM_FILE):
            try:
                with open(CUSTOM_FILE,"r") as f: return json.load(f)
            except Exception: pass
        return []

    def save_custom(self, data):
        with open(CUSTOM_FILE,"w") as f: json.dump(data,f,indent=2)

    # ── playback ──────────────────────────────────────────────
    def play_station(self, station):
        self.stop_station(silent=True)
        self.current_st = station
        self.elapsed    = 0
        # update UI
        self.np_bar.station_name = station["name"]
        self.np_bar.station_sub  = f"📍 {station['city']}  🎵 {station['genre']}"
        self.np_bar.is_playing   = False
        self.np_sc.update(station, status="⏳ Connecting…")
        self.goto("nowplaying")
        # stream in background
        threading.Thread(target=self._stream, args=(station,), daemon=True).start()

    def _stream(self, station):
        try:
            self.audio.play(station["url"])
            self.is_playing = True
            self.np_bar.is_playing = True
            Clock.schedule_once(lambda _: self.np_sc.update(station, status="● LIVE — Playing"), 1)
            if self._clock: self._clock.cancel()
            self._clock = Clock.schedule_interval(self._tick, 1)
        except Exception as e:
            Clock.schedule_once(lambda _: self.np_sc.update(station, status=f"❌ Error: {e}"), 0)

    def _tick(self, dt):
        if self.is_playing:
            self.elapsed += 1
            self.np_sc.update(self.current_st, status="● LIVE — Playing", elapsed=self.elapsed)

    def stop_station(self, silent=False):
        self.is_playing = False
        self.np_bar.is_playing = False
        if self._clock: self._clock.cancel(); self._clock = None
        self.audio.stop()
        self.elapsed = 0
        if not silent and self.current_st:
            self.np_sc.update(self.current_st, status="⏹ Stopped")

    def replay(self):
        if self.current_st: self.play_station(self.current_st)

    def set_volume(self, v):
        self.audio.set_volume(v)

    def prev_station(self):
        if not self.current_st: return
        flat = self._flat + self.load_custom()
        names= [s["name"] for s in flat]
        if self.current_st["name"] in names:
            i = names.index(self.current_st["name"])
            self.play_station(flat[(i-1)%len(flat)])

    def next_station(self):
        if not self.current_st: return
        flat = self._flat + self.load_custom()
        names= [s["name"] for s in flat]
        if self.current_st["name"] in names:
            i = names.index(self.current_st["name"])
            self.play_station(flat[(i+1)%len(flat)])

    def on_stop(self):
        self.audio.release()


if __name__ == "__main__":
    SouthIndiaFMApp().run()
