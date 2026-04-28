"""
DracoDaddy - Fully Autonomous Android Agent
First launch handles permissions, then clean chat interface
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.utils import platform
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
import subprocess
import threading
import json
import os

class SetupScreen(BoxLayout):
    """First-launch permission setup screen"""
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.orientation = 'vertical'
        self.padding = [20, 40]
        self.spacing = 20
        
        # Background
        with self.canvas.before:
            Color(0.06, 0.06, 0.06, 1)
            self.bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)
        
        # Title
        self.add_widget(Label(
            text='[size=32][color=ff4444]🐉[/color][/size]\n[size=24][b]DracoDaddy[/b][/size]',
            markup=True,
            size_hint_y=None,
            height='100dp'
        ))
        
        # Subtitle
        self.add_widget(Label(
            text='[size=16]Autonomous Android Agent[/size]',
            markup=True,
            size_hint_y=None,
            height='30dp'
        ))
        
        # Status area
        self.status_label = Label(
            text='[size=14]Checking capabilities...[/size]',
            markup=True,
            size_hint_y=None,
            height='40dp'
        )
        self.add_widget(self.status_label)
        
        # Permissions list
        self.perm_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.perm_layout.bind(minimum_height=self.perm_layout.setter('height'))
        self.add_widget(self.perm_layout)
        
        # Start setup button
        self.start_btn = Button(
            text='START SETUP',
            size_hint_y=None,
            height='50dp',
            background_normal='',
            background_color=(0.9, 0.2, 0.1, 1)
        )
        self.start_btn.bind(on_press=self.start_setup)
        self.add_widget(self.start_btn)
        
        # Check permissions after UI loads
        Clock.schedule_once(lambda dt: self.check_permissions(), 0.5)
    
    def _update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size
    
    def check_permissions(self):
        """Check what's available and show permission needs"""
        self.perm_layout.clear_widgets()
        
        permissions = []
        
        # Check Shizuku
        try:
            result = subprocess.run(['which', 'shizuku'], capture_output=True)
            if result.returncode == 0:
                permissions.append(('Shizuku', '✅ Ready', (0.2, 0.8, 0.2, 1)))
            else:
                permissions.append(('Shizuku', '❌ Need to install', (0.9, 0.2, 0.2, 1)))
        except:
            permissions.append(('Shizuku', '❌ Need to install', (0.9, 0.2, 0.2, 1)))
        
        # Check Termux tools
        for tool in ['termux-battery-status', 'termux-location', 'termux-camera-photo']:
            try:
                subprocess.run(['which', tool], capture_output=True, check=True)
                permissions.append((tool.replace('termux-', '').title(), '✅ Ready', (0.2, 0.8, 0.2, 1)))
                break
            except:
                pass
        else:
            permissions.append(('Termux Tools', '❌ Need AnyClaw app', (0.9, 0.2, 0.2, 1)))
        
        # Display permissions
        for name, status, color in permissions:
            row = BoxLayout(orientation='horizontal', size_hint_y=None, height='40dp', spacing=10)
            row.add_widget(Label(text=f'[size=14]{name}[/size]', markup=True, size_hint_x=0.6))
            status_label = Label(text=f'[size=14]{status}[/size]', markup=True, color=color, size_hint_x=0.4)
            row.add_widget(status_label)
            self.perm_layout.add_widget(row)
        
        self.status_label.text = '[size=14]Setup needed for full access[/size]'
    
    def start_setup(self, instance):
        """Send notification prompts for permissions"""
        self.status_label.text = '[size=14]Sending permission requests...[/size]'
        
        def send_notifications():
            # Send setup notifications
            try:
                subprocess.run([
                    'termux-notification',
                    '-t', 'DracoDaddy Setup',
                    '-c', 'Tap to grant Shizuku access',
                    '--id', '1',
                    '--action', 'android.settings.ACTION_MANAGE_OVERLAY_PERMISSION'
                ], capture_output=True)
                
                subprocess.run([
                    'termux-notification',
                    '-t', 'DracoDaddy: Device Access',
                    '-c', 'Allow DracoDaddy to control your device',
                    '--id', '2'
                ], capture_output=True)
                
                Clock.schedule_once(lambda dt: self._setup_done(), 1)
            except Exception as e:
                Clock.schedule_once(lambda dt: setattr(self.status_label, 'text', f'[size=14]Error: {str(e)}[/size]'), 0)
        
        threading.Thread(target=send_notifications, daemon=True).start()
    
    def _setup_done(self):
        self.status_label.text = '[size=14]✅ Setup notifications sent![/size]'
        self.start_btn.text = 'ENTER DRACODADDY'
        self.start_btn.unbind(on_press=self.start_setup)
        self.start_btn.bind(on_press=lambda x: self.app_ref.show_main_interface())


class ChatScreen(BoxLayout):
    """Main chat interface"""
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.orientation = 'vertical'
        self.padding = [10, 10]
        self.spacing = 10
        
        # Header
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height='50dp')
        header.add_widget(Label(
            text='[size=18][color=ff4444]🐉[/color] DracoDaddy[/size]',
            markup=True
        ))
        self.status = Label(
            text='[color=33ff33]●[/color] Ready',
            markup=True,
            size_hint_x=None,
            width='100dp'
        )
        header.add_widget(self.status)
        self.add_widget(header)
        
        # Quick actions
        actions = BoxLayout(orientation='horizontal', size_hint_y=None, height='40dp', spacing=5)
        for action in ['📸', '🔋', '📍', '📱']:
            btn = Button(text=action, font_size='18sp')
            btn.bind(on_press=lambda x, a=action: self.quick_action(a))
            actions.add_widget(btn)
        self.add_widget(actions)
        
        # Messages
        self.scroll = ScrollView()
        self.messages = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        self.messages.bind(minimum_height=self.messages.setter('height'))
        self.scroll.add_widget(self.messages)
        self.add_widget(self.scroll)
        
        # Input
        input_row = BoxLayout(orientation='horizontal', size_hint_y=None, height='50dp')
        self.text_input = TextInput(
            hint_text='Tell DracoDaddy what to do...',
            multiline=False,
            background_normal='',
            background_active='',
            background_color=(0.15, 0.15, 0.15, 1)
        )
        self.text_input.bind(on_text_validate=self.send_message)
        input_row.add_widget(self.text_input)
        
        send_btn = Button(
            text='▶',
            size_hint_x=None,
            width='50dp',
            background_normal='',
            background_color=(0.9, 0.2, 0.1, 1)
        )
        send_btn.bind(on_press=self.send_message)
        input_row.add_widget(send_btn)
        self.add_widget(input_row)
        
        # Welcome message
        self.add_message('system', '🔥 DracoDaddy is online!\nI can control your device with shell commands, Shizuku, and intents.')
    
    def quick_action(self, action):
        commands = {
            '📸': 'Take a screenshot',
            '🔋': 'Check battery status',
            '📍': 'Get my location',
            '📱': 'List installed apps'
        }
        if action in commands:
            self.text_input.text = commands[action]
            self.send_message(None)
    
    def send_message(self, instance):
        text = self.text_input.text.strip()
        if not text:
            return
        
        self.add_message('user', text)
        self.text_input.text = ''
        
        threading.Thread(target=self.process_command, args=(text,), daemon=True).start()
    
    def process_command(self, command):
        command_lower = command.lower()
        
        if 'screenshot' in command_lower:
            self.execute_shell(['shizuku', 'screencap', '-p', '/sdcard/screen.png'], 'Screenshot')
        elif 'battery' in command_lower:
            self.execute_shell(['termux-battery-status'], 'Battery')
        elif 'location' in command_lower:
            self.execute_shell(['termux-location'], 'Location')
        elif 'app' in command_lower:
            self.execute_shell(['shizuku', 'pm', 'list', 'packages', '-3'], 'Apps')
        elif 'photo' in command_lower or 'camera' in command_lower:
            self.execute_shell(['termux-camera-photo', '-c', '0', '/sdcard/photo.jpg'], 'Photo')
        else:
            Clock.schedule_once(lambda dt: self.add_message('agent', f'🤔 Processing: {command}'), 0)
            self.execute_shell(command.split(), 'Result')
    
    def execute_shell(self, cmd, action):
        def run():
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    output = result.stdout[:200] if result.stdout else f'{action} done'
                    Clock.schedule_once(lambda dt: self.add_message('agent', f'✅ {action}:\n{output}'), 0)
                else:
                    Clock.schedule_once(lambda dt: self.add_message('agent', f'❌ Error: {result.stderr}'), 0)
            except FileNotFoundError:
                Clock.schedule_once(lambda dt: self.add_message('agent', f'❌ Command not found: {cmd[0]}\nInstall AnyClaw for full access.'), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: self.add_message('agent', f'❌ Error: {str(e)}'), 0)
        
        threading.Thread(target=run, daemon=True).start()
    
    def add_message(self, role, content):
        if role == 'user':
            text = f'[color=66aaff]You:[/color] {content}'
        elif role == 'agent':
            text = f'[color=ff6633]🐉 Me:[/color] {content}'
        else:
            text = f'[color=aaaaaa]{content}[/color]'
        
        msg = Label(
            text=text,
            markup=True,
            size_hint_y=None,
            text_size=(Window.width - 40, None),
            halign='left'
        )
        msg.bind(texture_size=msg.setter('size'))
        self.messages.add_widget(msg)
        Clock.schedule_once(lambda dt: setattr(self.scroll, 'scroll_y', 0), 0.1)


class DracoDaddyApp(App):
    def build(self):
        self.use_kivy_settings = False
        self.title = 'DracoDaddy'
        
        # Check if setup done
        self.setup_done = self.check_setup()
        
        self.root = FloatLayout()
        
        if self.setup_done:
            self.show_main_interface()
        else:
            self.root.add_widget(SetupScreen(self))
        
        return self.root
    
    def check_setup(self):
        return os.path.exists('/data/data/com.termux/files/home/.dracodaddy_setup')
    
    def show_main_interface(self):
        self.root.clear_widgets()
        self.root.add_widget(ChatScreen(self))
        # Mark setup done
        try:
            subprocess.run(['touch', '/data/data/com.termux/files/home/.dracodaddy_setup'], capture_output=True)
        except:
            pass

if __name__ == '__main__':
    DracoDaddyApp().run()
