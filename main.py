from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
import random

PIGMENTS = {
    "RED": (0.90, 0.12, 0.18),
    "BLUE": (0.12, 0.38, 0.92),
    "YELLOW": (1.00, 0.78, 0.12),
    "GREEN": (0.12, 0.68, 0.38),
    "WHITE": (0.94, 0.95, 0.98),
    "BLACK": (0.08, 0.09, 0.13),
}
BG = (0.035, 0.055, 0.10, 1)
GOLD = (0.88, 0.70, 0.36, 1)
INK = (0.06, 0.08, 0.13, 1)

class Panel(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.075, 0.095, 0.15, 1)
            self.bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(18)])
        self.bind(pos=self._sync, size=self._sync)
    def _sync(self, *_):
        self.bg.pos, self.bg.size = self.pos, self.size

def styled_button(text, callback, color=GOLD, text_color=INK, height=48):
    b = Button(text=text, size_hint_y=None, height=dp(height),
               background_normal="", background_down="",
               background_color=color, color=text_color,
               font_size="15sp", bold=True)
    b.bind(on_release=lambda *_: callback())
    return b

class LabScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.amount = 1
        self.mix = [0, 0, 0, 0, 0, 0]
        self.target = self.random_target()
        self.hints = 2
        root = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        with root.canvas.before:
            Color(*BG)
            self.bg = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._bg_sync, size=self._bg_sync)
        header = BoxLayout(size_hint_y=None, height=dp(44))
        header.add_widget(Label(text="[b]MAHDI[/b]  [color=#DDB35C]COLOR LAB[/color]", markup=True,
                                font_size="20sp", halign="left"))
        header.add_widget(styled_button("MENU", lambda: setattr(self.manager, "current", "home"), height=40))
        root.add_widget(header)

        self.status = Label(text="TARGET COLOR", size_hint_y=None, height=dp(28),
                            color=GOLD, bold=True, font_size="14sp")
        root.add_widget(self.status)
        self.target_view = Widget(size_hint_y=None, height=dp(76))
        with self.target_view.canvas:
            Color(*self.target)
            self.target_shape = RoundedRectangle(pos=(0,0), size=(dp(90),dp(52)), radius=[dp(12)])
        self.target_view.bind(pos=self.draw_target, size=self.draw_target)
        root.add_widget(self.target_view)

        self.mix_view = Widget(size_hint_y=None, height=dp(155))
        with self.mix_view.canvas:
            Color(0.70, 0.84, 0.93, 0.18)
            self.glass = RoundedRectangle(pos=(0,0), size=(dp(150),dp(120)), radius=[dp(18)])
            Color(0.85, 0.92, 1, 0.6)
            self.glass_line = Line(rounded_rectangle=(0,0,dp(150),dp(120),dp(18)), width=1.2)
            Color(0.4,0.65,0.9,1)
            self.liquid = RoundedRectangle(pos=(0,0), size=(dp(140),dp(4)), radius=[dp(12)])
        self.mix_view.bind(pos=self.draw_mix, size=self.draw_mix)
        root.add_widget(self.mix_view)

        self.mix_label = Label(text="Your mixture: empty", size_hint_y=None, height=dp(28),
                               color=(0.85,0.88,0.94,1), font_size="13sp")
        root.add_widget(self.mix_label)
        controls = GridLayout(cols=3, spacing=dp(7), size_hint_y=None, height=dp(130))
        for name, rgb in PIGMENTS.items():
            idx = list(PIGMENTS).index(name)
            btn = Button(text=name, background_normal="", background_color=(*rgb,1),
                         color=(0.04,0.05,0.08,1) if name in ("WHITE","YELLOW") else (1,1,1,1),
                         bold=True, font_size="13sp")
            btn.bind(on_release=lambda _, i=idx: self.add_pigment(i))
            controls.add_widget(btn)
        root.add_widget(controls)

        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(7))
        row.add_widget(styled_button("−", lambda: self.change_amount(-1), height=44))
        self.amount_label = Label(text="DROPS: 1", color=GOLD, bold=True)
        row.add_widget(self.amount_label)
        row.add_widget(styled_button("+", lambda: self.change_amount(1), height=44))
        root.add_widget(row)

        actions = GridLayout(cols=2, spacing=dp(7), size_hint_y=None, height=dp(96))
        actions.add_widget(styled_button("CHECK", self.check))
        actions.add_widget(styled_button("HINT", self.hint, color=(0.22,0.32,0.48,1), text_color=(1,1,1,1)))
        actions.add_widget(styled_button("CLEAR", self.clear, color=(0.22,0.32,0.48,1), text_color=(1,1,1,1)))
        actions.add_widget(styled_button("NEW TARGET", self.new_target))
        root.add_widget(actions)
        self.feedback = Label(text="Mix the pigments to match the target.", color=(0.82,0.86,0.93,1),
                              font_size="13sp", size_hint_y=None, height=dp(38))
        root.add_widget(self.feedback)
        self.add_widget(root)
        self.draw_target()
        self.draw_mix()

    def _bg_sync(self, obj, *_):
        self.bg.pos, self.bg.size = obj.pos, obj.size
    def random_target(self):
        return (random.uniform(.12,.95), random.uniform(.12,.95), random.uniform(.12,.95), 1)
    def draw_target(self, *_):
        w,h=self.target_view.size
        self.target_shape.pos=(self.target_view.x+(w-dp(90))/2,self.target_view.y+(h-dp(52))/2)
        self.target_shape.size=(dp(90),dp(52))
    def draw_mix(self, *_):
        w,h=self.mix_view.size
        x=self.mix_view.x+(w-dp(150))/2
        y=self.mix_view.y+(h-dp(120))/2
        self.glass.pos=(x,y); self.glass.size=(dp(150),dp(120))
        self.glass_line.rounded_rectangle=(x,y,dp(150),dp(120),dp(18))
        self.liquid.pos=(x+dp(5),y+dp(7))
        self.liquid.size=(dp(140),dp(4) if not any(self.mix) else dp(15+min(sum(self.mix),6)*9))
    def add_pigment(self, idx):
        self.mix[idx] += self.amount
        self.update_mix()
    def change_amount(self, d):
        self.amount=max(1,min(5,self.amount+d))
        self.amount_label.text=f"DROPS: {self.amount}"
    def update_mix(self):
        total=sum(self.mix)
        if total:
            rgb=[sum(PIGMENTS[k][c]*self.mix[i] for i,k in enumerate(PIGMENTS))/total for c in range(3)]
            self.liquid_color=(*rgb,1)
            self.liquid.size=(dp(140),dp(15+min(total,6)*9))
            self.mix_label.text="Mixture: " + "  ".join(f"{k}:{v}" for k,v in zip(PIGMENTS,self.mix) if v)
        else:
            self.liquid_color=(0.2,0.25,0.32,1)
            self.mix_label.text="Your mixture: empty"
        self.mix_view.canvas.remove_group("liquid_color")
        with self.mix_view.canvas:
            Color(*self.liquid_color, group="liquid_color")
        self.draw_mix()
    def clear(self):
        self.mix=[0]*6
        self.update_mix()
        self.feedback.text="Vessel cleared. Try another combination."
    def new_target(self):
        self.target=self.random_target()
        self.target_shape.canvas if False else None
        self.target_view.canvas.clear()
        with self.target_view.canvas:
            Color(*self.target)
            self.target_shape=RoundedRectangle(pos=(0,0),size=(dp(90),dp(52)),radius=[dp(12)])
        self.draw_target()
        self.clear()
        self.hints=2
        self.feedback.text="A new target is ready!"
    def current_rgb(self):
        total=sum(self.mix)
        if not total: return (0,0,0)
        return tuple(sum(PIGMENTS[k][c]*self.mix[i] for i,k in enumerate(PIGMENTS))/total for c in range(3))
    def check(self):
        if not sum(self.mix):
            self.feedback.text="Add some pigments first."
            return
        rgb=self.current_rgb()
        error=sum((rgb[i]-self.target[i])**2 for i in range(3))**.5
        score=max(0,round(100*(1-error/(3**.5))))
        self.feedback.text=f"COLOR MATCH: {score}%  —  " + ("Excellent!" if score>=85 else "Keep experimenting!")
    def hint(self):
        if self.hints<=0:
            self.feedback.text="No hints left for this target."
            return
        self.hints-=1
        # Give a gentle clue about the target's strongest channel.
        i=max(range(3),key=lambda j:self.target[j])
        names=["RED","GREEN","BLUE"]
        self.feedback.text=f"HINT: This target has a strong {names[i]} component. ({self.hints} left)"

class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root=BoxLayout(orientation="vertical",padding=dp(28),spacing=dp(16))
        with root.canvas.before:
            Color(*BG); self.bg=RoundedRectangle(pos=root.pos,size=root.size)
        root.bind(pos=lambda o,*_:setattr(self.bg,"pos",o.pos),size=lambda o,*_:setattr(self.bg,"size",o.size))
        root.add_widget(Widget())
        root.add_widget(Label(text="[b]MAHDI[/b]",markup=True,font_size="46sp",color=(1,1,1,1),size_hint_y=None,height=dp(65)))
        root.add_widget(Label(text="[color=#DDB35C]COLOR LAB[/color]",markup=True,font_size="25sp",size_hint_y=None,height=dp(42)))
        root.add_widget(Label(text="Think in colors. Mix. Match. Master.",font_size="14sp",color=(.72,.78,.87,1),size_hint_y=None,height=dp(35)))
        root.add_widget(Widget())
        root.add_widget(styled_button("START",lambda:setattr(self.manager,"current","lab")))
        root.add_widget(styled_button("THE STORY",lambda:setattr(self.manager,"current","story"),color=(.22,.32,.48,1),text_color=(1,1,1,1)))
        root.add_widget(Widget())
        self.add_widget(root)

class StoryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root=BoxLayout(orientation="vertical",padding=dp(20),spacing=dp(12))
        with root.canvas.before:
            Color(*BG); self.bg=RoundedRectangle(pos=root.pos,size=root.size)
        root.bind(pos=lambda o,*_:setattr(self.bg,"pos",o.pos),size=lambda o,*_:setattr(self.bg,"size",o.size))
        root.add_widget(Label(text="[b]THE STORY[/b]",markup=True,font_size="25sp",color=GOLD,size_hint_y=None,height=dp(55)))
        root.add_widget(Label(text="Every color begins as an idea.\\n\\nIn the Color Lab, six simple pigments become a world of possibilities. Observe the target, experiment with each drop, and learn how small changes can create a whole new shade.\\n\\nThere is no single path to discovery. Be patient, trust your curiosity, and enjoy the art of mixing.",font_size="16sp",color=(.88,.9,.95,1),halign="center",valign="middle"))
        root.add_widget(styled_button("BACK",lambda:setattr(self.manager,"current","home")))
        self.add_widget(root)

class ColorLabApp(App):
    def build(self):
        Window.clearcolor=BG
        sm=ScreenManager(transition=FadeTransition())
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(LabScreen(name="lab"))
        sm.add_widget(StoryScreen(name="story"))
        return sm

if __name__ == "__main__":
    ColorLabApp().run()