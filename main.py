from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.clock import Clock
import socket
from zeroconf import Zeroconf, ServiceBrowser

try:
    from jnius import autoclass
    from android.runnable import run_on_ui_thread
    WebView = autoclass('android.webkit.WebView')
    WebViewClient = autoclass('android.webkit.WebViewClient')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
except ImportError:
    WebView = None
    def run_on_ui_thread(f): return f

class CastApp(App):
    def build(self):
        self.entered_pin = ""
        self.correct_pin = ""
        self.server_url = ""
        
        self.layout = BoxLayout(orientation='vertical', padding=50, spacing=20)
        self.status_label = Label(text="📡 Scanning Wi-Fi for Cast Server...", font_size='30sp', color=(1, 0.8, 0, 1))
        self.layout.add_widget(self.status_label)
        
        self.pin_label = Label(text="_ _ _ _", font_size='60sp', color=(1, 1, 1, 1))
        self.layout.add_widget(self.pin_label)
        
        self.numpad = GridLayout(cols=3, spacing=10, size_hint_y=None, height=400)
        self.numpad.opacity = 0
        self.numpad.disabled = True
        
        for i in range(1, 10):
            btn = Button(text=str(i), font_size='40sp', background_color=(0.2, 0.4, 0.6, 1))
            btn.bind(on_press=self.add_digit)
            self.numpad.add_widget(btn)
            
        btn_clear = Button(text="CLEAR", font_size='30sp', background_color=(0.8, 0.2, 0.2, 1))
        btn_clear.bind(on_press=self.clear_pin)
        self.numpad.add_widget(btn_clear)
        
        btn_0 = Button(text="0", font_size='40sp', background_color=(0.2, 0.4, 0.6, 1))
        btn_0.bind(on_press=self.add_digit)
        self.numpad.add_widget(btn_0)
        
        btn_connect = Button(text="CONNECT", font_size='30sp', background_color=(0.2, 0.8, 0.2, 1))
        btn_connect.bind(on_press=self.connect_to_server)
        self.numpad.add_widget(btn_connect)
        
        self.layout.add_widget(self.numpad)
        
        self.zeroconf = Zeroconf()
        self.browser = ServiceBrowser(self.zeroconf, "_cast._tcp.local.", self)
        return self.layout

    def add_service(self, zeroconf, type, name):
        info = zeroconf.get_service_info(type, name)
        if info:
            ip = socket.inet_ntoa(info.addresses[0])
            port = info.port
            pin = info.properties.get(b'pin', b'').decode('utf-8')
            Clock.schedule_once(lambda dt: self.found_server(ip, port, pin))

    def found_server(self, ip, port, pin):
        self.server_url = f"http://{ip}:{port}/"
        self.correct_pin = pin
        self.status_label.text = "✅ Server Found! Enter PIN:"
        self.numpad.opacity = 1
        self.numpad.disabled = False

    def add_digit(self, instance):
        if len(self.entered_pin) < 4:
            self.entered_pin += instance.text
            self.update_display()

    def clear_pin(self, instance):
        self.entered_pin = ""
        self.update_display()

    def update_display(self):
        display = list("_ _ _ _")
        for i, char in enumerate(self.entered_pin):
            display[i*2] = char
        self.pin_label.text = "".join(display)

    def connect_to_server(self, instance):
        if self.entered_pin == self.correct_pin:
            self.status_label.text = "Connecting..."
            self.numpad.opacity = 0
            self.numpad.disabled = True
            self.show_webview()
        else:
            self.status_label.text = "❌ Wrong PIN. Try again."
            self.clear_pin(None)

    @run_on_ui_thread
    def show_webview(self):
        if WebView is None:
            self.status_label.text = "WebView not available"
            return
        try:
            activity = PythonActivity.mActivity
            webview = WebView(activity)
            settings = webview.getSettings()
            settings.setJavaScriptEnabled(True)
            settings.setMediaPlaybackRequiresUserGesture(False)
            webview.setWebViewClient(WebViewClient())
            webview.loadUrl(self.server_url)
            activity.setContentView(webview)
        except Exception as e:
            print(f"WebView error: {e}")

if __name__ == '__main__':
    CastApp().run()
