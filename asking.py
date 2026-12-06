# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Questions answered through converse, not get_response().

get_response() waits in a second ("killable") thread and hands the answer
back through shared dictionaries. Where there are no real threads (Emkay in
the browser) that came apart: an old answer was handed back to every later
question, and "stop" never reached the wait. Here the question is spoken,
the skill makes itself active, and the user's next utterance comes to
converse(), which hands it to the waiting question - one Event per session,
nothing else. "stop" (ovos-core's stop pipeline comes before converse) wakes
the same Event, so a question ends at once.

The same file is in every quiz skill of emkay-voice; keep them alike.
"""
import threading

from ovos_bus_client.message import Message
from ovos_bus_client.session import SessionManager

try:
    from ovos_bus_client.message import dig_for_message
except ImportError:  # older ovos-bus-client
    def dig_for_message():
        return None

#: Seconds to wait for an answer before listening once more.
ANSWER_WAIT = 20


def session_id(message):
    try:
        return SessionManager.get(message).session_id
    except Exception:  # no usable session in the message
        return "default"


class Asking:
    """Mixed into a ConversationalSkill. The skill calls listen_for_answer()
    where it used to call get_response() (ask_yes_no() for ask_yesno()),
    and wake() on stop. A skill with its own converse() asks answer_wanted()
    and take_answer() first."""

    def _waiters(self):
        waiters = self.__dict__.get("_asking_waiters")
        if waiters is None:
            waiters = self.__dict__["_asking_waiters"] = {}
        return waiters

    def _waiter(self, sid):
        return self._waiters().setdefault(sid, {"event": threading.Event(), "answer": None, "open": False})

    def listen_for_answer(self, dialog="", data=None, num_retries=2, message=None):
        """Say the question and wait for the next thing the user says.
        Returns it, or None when nothing came after num_retries more
        listening windows, or when wake() ended the wait."""
        message = message or dig_for_message()
        # asked outside a handler (a thread of the skill's own): the answer may
        # come from whichever session, as there is no telling which one asked
        sid = session_id(message) if message is not None else "*"
        message = message or Message("")
        waiter = self._waiter(sid)
        waiter["answer"] = None
        waiter["event"].clear()
        waiter["open"] = True
        try:
            self.keep_active()
            if dialog:
                self.speak_dialog(dialog, data or {}, expect_response=True, wait=True)
            else:
                self.bus.emit(message.forward("mycroft.mic.listen"))
            tries = 0
            while not waiter["event"].wait(self._answer_wait()):
                tries += 1
                if tries > num_retries:
                    break
                self.keep_active()
                self.bus.emit(message.forward("mycroft.mic.listen"))
            return waiter["answer"]
        finally:
            waiter["open"] = False

    def ask_yes_no(self, dialog, data=None, message=None):
        """ask_yesno() through converse: "yes", "no", what else was said, or None."""
        response = self.listen_for_answer(dialog=dialog, data=data, num_retries=0, message=message)
        if not response:
            return None
        try:
            answer = self._get_yesno_engine().yes_or_no(question=dialog, response=response, lang=self.lang)
        except Exception:  # no yes/no engine in this ovos-workshop
            answer = None
        return "yes" if answer is True else "no" if answer is False else response

    def _answer_wait(self):
        try:
            return float(self.config_core.get("skills", {}).get("get_response_timeout", ANSWER_WAIT))
        except Exception:
            return ANSWER_WAIT

    def wake(self, sid=None):
        """End the wait of a question (of one session, or of all)."""
        for key, waiter in list(self._waiters().items()):
            if sid is None or key == sid:
                waiter["answer"] = None
                waiter["event"].set()

    def keep_active(self):
        try:
            self.activate()
        except Exception:
            pass

    def leave(self):
        """Out of the active skills: what is said is everybody's again."""
        try:
            self.deactivate()
        except Exception:
            pass

    # -- converse: ovos-core asks the active skills first ---------------------

    def _open_waiter(self, message):
        waiters = self._waiters()
        for key in (session_id(message), "*"):
            waiter = waiters.get(key)
            if waiter and waiter["open"]:
                return waiter
        return None

    def is_asking(self):
        """A question is waiting for its answer (in any session)."""
        return any(w["open"] for w in self._waiters().values())

    def answer_wanted(self, message=None):
        return self._open_waiter(message) is not None

    def take_answer(self, message=None):
        """Hand what was said to the question waiting for it; False if none waits."""
        waiter = self._open_waiter(message)
        utterances = (message.data.get("utterances") if message else None) or []
        if not (waiter and utterances and utterances[0]):
            return False
        waiter["answer"] = utterances[0]
        waiter["open"] = False
        waiter["event"].set()
        return True

    def can_converse(self, message=None):
        return self.answer_wanted(message)

    def converse(self, message=None):
        return self.take_answer(message)
