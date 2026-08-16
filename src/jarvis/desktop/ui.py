from __future__ import annotations

import asyncio
import json
from datetime import datetime
import logging

from jarvis.brain.orchestrator import JarvisOrchestrator
from jarvis.config.loader import load_settings
from jarvis.models.schemas import UserRequest

logger = logging.getLogger(__name__)

try:
    from PySide6.QtCore import Qt, QThread, Signal, Slot
    from PySide6.QtGui import QFont, QColor, QPalette
    from PySide6.QtWidgets import (
        QApplication,
        QCheckBox,
        QComboBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMessageBox,
        QPushButton,
        QTextEdit,
        QVBoxLayout,
        QWidget,
    )
except ImportError:
    QApplication = None
    QCheckBox = None
    QComboBox = None
    QHBoxLayout = None
    QLabel = None
    QLineEdit = None
    QMainWindow = object
    QMessageBox = None
    QPushButton = None
    QTextEdit = None
    QVBoxLayout = None
    QWidget = None
    Qt = None


# Worker thread for background voice listening
class VoiceListenerWorker(QThread):
    transcription_ready = Signal(str)

    def __init__(self, orchestrator: JarvisOrchestrator, language: str):
        super().__init__()
        self.orchestrator = orchestrator
        self.language = language

    def run(self):
        text = ""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            text = loop.run_until_complete(
                self.orchestrator.voice.listen(timeout=5, phrase_time_limit=8, language=self.language)
            )
            loop.close()
        except Exception as e:
            logger.error(f"VoiceListenerWorker error: {e}")
            text = ""
        finally:
            self.transcription_ready.emit(text or "")


class JarvisWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = load_settings()
        self.orchestrator = JarvisOrchestrator.from_settings(self.settings)
        self._loop = asyncio.new_event_loop()
        self._busy = False
        self._listening = False
        self._voice_worker = None

        self.setWindowTitle("JARVIS — AI Desktop Operating Assistant")
        self.resize(1000, 720)

        if QWidget is None:
            return

        self._apply_dark_theme()

        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Header Title & Status
        header_layout = QHBoxLayout()
        title = QLabel("🤖 JARVIS AI ASSISTANT")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #00d2ff;")

        self.status = QLabel("● Ready")
        self.status.setStyleSheet("font-size: 14px; font-weight: bold; color: #00ff88;")

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.status)

        # Conversation Output Box
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet("""
            QTextEdit {
                background-color: #121824;
                color: #e0e6ed;
                border: 1px solid #1e293b;
                border-radius: 8px;
                font-family: 'Consolas', 'Segoe UI', sans-serif;
                font-size: 14px;
                padding: 12px;
            }
        """)
        self.output.setPlaceholderText("JARVIS is ready. Type a command or press 🎙️ Listen to speak (Tamil / English).")

        # Input Row (Text Input + Voice Mic Button)
        input_layout = QHBoxLayout()

        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("Say or type a command... (e.g. 'Open WhatsApp and send hello to John')")
        self.prompt_input.setStyleSheet("""
            QLineEdit {
                background-color: #1e293b;
                color: #ffffff;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
            }
        """)
        self.prompt_input.returnPressed.connect(self.handle_submit)

        self.mic_button = QPushButton("🎙️ Listen")
        self.mic_button.setStyleSheet("""
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px 18px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #0369a1; }
        """)
        self.mic_button.clicked.connect(self.handle_voice_input)

        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #059669; }
        """)
        self.send_button.clicked.connect(self.handle_submit)

        input_layout.addWidget(self.prompt_input, 4)
        input_layout.addWidget(self.mic_button, 1)
        input_layout.addWidget(self.send_button, 1)

        # Controls Bar (Language Selector + Speech Checkbox + Safety Gate)
        controls_layout = QHBoxLayout()

        lang_label = QLabel("Voice Language:")
        lang_label.setStyleSheet("color: #94a3b8; font-weight: bold;")
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English (en-US)", "Tamil (ta-IN)"])
        self.lang_combo.setStyleSheet("background-color: #1e293b; color: white; padding: 4px 8px; border-radius: 4px;")

        self.speak_box = QCheckBox("🔊 Speak Aloud")
        self.speak_box.setChecked(True)
        self.speak_box.setStyleSheet("color: #cbd5e1; font-size: 13px;")

        self.permission_label = QLabel("🛡️ Permission Gate: ACTIVE (Requires Approval)")
        self.permission_label.setStyleSheet("color: #f59e0b; font-size: 12px; font-weight: bold;")

        controls_layout.addWidget(lang_label)
        controls_layout.addWidget(self.lang_combo)
        controls_layout.addSpacing(15)
        controls_layout.addWidget(self.speak_box)
        controls_layout.addStretch()
        controls_layout.addWidget(self.permission_label)

        layout.addLayout(header_layout)
        layout.addWidget(self.output)
        layout.addLayout(input_layout)
        layout.addLayout(controls_layout)

        self.setCentralWidget(container)
        self._bootstrap_orchestrator()

    def _apply_dark_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#0f172a"))
        palette.setColor(QPalette.ColorRole.WindowText, QColor("#f8fafc"))
        palette.setColor(QPalette.ColorRole.Base, QColor("#121824"))
        palette.setColor(QPalette.ColorRole.Text, QColor("#f8fafc"))
        self.setPalette(palette)

    def _bootstrap_orchestrator(self) -> None:
        self._loop.run_until_complete(self.orchestrator.start())
        self.append_message("SYSTEM", "JARVIS initialised with Gemini provider, Tamil/English voice support & Security Gate.")

    def handle_voice_input(self) -> None:
        if self._listening:
            return

        self._listening = True
        self.mic_button.setEnabled(False)
        self.mic_button.setText("🎙️ Listening...")
        self._set_status("Listening to microphone...", "#3b82f6")

        lang_code = "ta-IN" if "Tamil" in self.lang_combo.currentText() else "en-US"
        self._voice_worker = VoiceListenerWorker(self.orchestrator, language=lang_code)
        self._voice_worker.transcription_ready.connect(self._on_voice_transcribed)
        self._voice_worker.start()

    def _on_voice_transcribed(self, text: str) -> None:
        self.mic_button.setEnabled(True)
        self.mic_button.setText("🎙️ Listen")
        self._listening = False

        if not text.strip():
            self._set_status("Could not hear speech clearly. Try typing or speaking again.", "#ef4444")
            return

        self.prompt_input.setText(text)
        self.handle_submit()

    def handle_submit(self) -> None:
        prompt = self.prompt_input.text().strip()
        if not prompt:
            return

        # Override any background listening state
        self._listening = False
        self.mic_button.setEnabled(True)
        self.mic_button.setText("🎙️ Listen")

        if self._busy:
            return

        self._busy = True
        try:
            self._set_status("Thinking & Reasoning...", "#a855f7")
            self.append_message("USER", prompt)
            self.prompt_input.clear()
            self._process_events()

            speak_enabled = self.speak_box.isChecked()

            # Query AI Provider for task plan & execution
            result = self._loop.run_until_complete(
                self.orchestrator.handle_request(
                    UserRequest(text=prompt),
                    confirmed=False,
                    speak_response=speak_enabled,
                )
            )

            self._render_result(prompt, result)
        except Exception as e:
            logger.error(f"Error processing prompt: {e}")
            self.append_message("SYSTEM", f"❌ Error executing task: {e}")
        finally:
            self._busy = False
            self._set_status("Ready", "#00ff88")

    def _render_result(self, prompt: str, result: dict) -> None:
        execution = result.get("execution", {})
        plan = result.get("plan", {})
        response = result.get("response", "")

        if response:
            self.append_message("JARVIS", response)

        # Check if plan contains steps requiring user permission
        steps = plan.get("steps", [])
        if execution.get("confirmation_required") or any(s.get("requires_confirmation") for s in steps):
            self._set_status("Waiting for User Permission...", "#f59e0b")

            approved = self._ask_user_permission(plan)
            if approved:
                self.append_message("SECURITY GATE", "✅ User Approved Execution. Running task...")
                self._set_status("Executing Approved Plan...", "#06b6d4")
                self._process_events()

                # Run confirmed execution
                confirmed_result = self._loop.run_until_complete(
                    self.orchestrator.handle_request(
                        UserRequest(text=prompt),
                        confirmed=True,
                        speak_response=False,
                    )
                )

                exec_data = confirmed_result.get("execution", {})
                self.append_message("EXECUTION RESULT", json.dumps(exec_data, indent=2, default=str))
                self._set_status("Task Completed Successfully", "#10b981")
            else:
                self.append_message("SECURITY GATE", "❌ Execution Cancelled by User Permission Gate.")
                self._set_status("Cancelled by User", "#ef4444")
            return

        self.append_message("EXECUTION", json.dumps(execution, indent=2, default=str))

    def _ask_user_permission(self, plan: dict) -> bool:
        """Prompts user permission dialog before executing laptop actions."""
        if QMessageBox is None:
            return False

        steps_summary = "\n".join([
            f"• Action: {s.get('action')} | Target: {s.get('target')} | Args: {s.get('args')}"
            for s in plan.get("steps", [])
        ])

        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("🛡️ Security & Permission Gate")
        msg_box.setIcon(QMessageBox.Icon.Question)
        msg_box.setText(f"JARVIS is requesting permission to execute the following task on your laptop:\n\n{steps_summary}")
        msg_box.setInformativeText("Do you approve JARVIS to execute these actions?")
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.Yes)

        reply = msg_box.exec()
        return reply == QMessageBox.StandardButton.Yes

    def append_message(self, speaker: str, text: str) -> None:
        if QTextEdit is None:
            return
        timestamp = datetime.now().strftime("%H:%M:%S")

        colors = {
            "USER": "#38bdf8",
            "JARVIS": "#a78bfa",
            "SECURITY GATE": "#fbbf24",
            "EXECUTION": "#34d399",
            "SYSTEM": "#94a3b8",
        }
        color = colors.get(speaker, "#ffffff")

        html = f"""<div style="margin-bottom: 8px;">
            <span style="color: #64748b; font-size: 11px;">[{timestamp}]</span>
            <b style="color: {color};"> {speaker}:</b>
            <span style="color: #f1f5f9;"> {text}</span>
        </div>"""
        self.output.append(html)

    def _set_status(self, text: str, color_hex: str = "#00ff88") -> None:
        if QLabel is None:
            return
        self.status.setText(f"● {text}")
        self.status.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {color_hex};")
        self._process_events()

    def _process_events(self) -> None:
        if QApplication is None:
            return
        QApplication.processEvents()


def create_application() -> QApplication | None:
    if QApplication is None:
        return None
    return QApplication([])


def create_window() -> JarvisWindow | None:
    if QApplication is None:
        return None
    return JarvisWindow()


JarvisMainWindow = JarvisWindow
