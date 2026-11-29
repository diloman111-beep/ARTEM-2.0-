from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

class ArtemApp(App):

    def build(self):
        layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        layout.add_widget(Label(
            text="АРТЁМ 2.0",
            font_size=32
        ))

        self.status = Label(
            text="Привет! Я готов к работе!",
            font_size=20
        )
        layout.add_widget(self.status)

        self.message = TextInput(
            hint_text="Напиши сообщение...",
            multiline=False,
            size_hint_y=0.2
        )
        layout.add_widget(self.message)

        send = Button(
            text="ОТПРАВИТЬ",
            font_size=20
        )
        send.bind(on_press=self.send_message)
        layout.add_widget(send)

        start = Button(
            text="ЗАПУСТИТЬ АРТЁМ",
            font_size=20
        )
        start.bind(on_press=self.start_artem)
        layout.add_widget(start)

        return layout

    def start_artem(self, instance):
        self.status.text = "АРТЁМ 2.0 запущен!"

    def send_message(self, instance):
        message = self.message.text.strip()
        if message:
            self.status.text = "Ты написал: " + message
            self.message.text = ""
        else:
            self.status.text = "Напиши сообщение!"

ArtemApp().run()
