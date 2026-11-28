from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button

class ArtemApp(App):
    def build(self):
        layout = BoxLayout(
            orientation="vertical",
            padding=25,
            spacing=20
        )

        layout.add_widget(Label(
            text="АРТЁМ-2.0",
            font_size=32
        ))

        self.status = Label(
            text="Я готов к работе!",
            font_size=22
        )
        layout.add_widget(self.status)

        button = Button(
            text="ЗАПУСТИТЬ АРТЁМ",
            font_size=22
        )
        button.bind(on_press=self.start_artem)
        layout.add_widget(button)

        return layout

    def start_artem(self, instance):
        self.status.text = "Привет! Я АРТЁМ-2.0!"

ArtemApp().run()
