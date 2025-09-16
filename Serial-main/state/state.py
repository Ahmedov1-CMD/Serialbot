from aiogram.fsm.state import State, StatesGroup

class AddMovie(StatesGroup):
    serial_id = State()
    file_id = State()


class SerialCode(StatesGroup):
    code = State()

class SerialAdd(StatesGroup):
    lang_id = State()
    state_id = State()
    album_url = State()
    name = State()


class StateAdd(StatesGroup):
    name = State()


class AdminAdd(StatesGroup):
    id = State()


class ChanelAdd(StatesGroup):
    id = State()

class SendMovie(StatesGroup):
    id = State()

class AddChannel(SendMovie):
    id = State()


class SendUserMessage(StatesGroup):
    message_id = State()
    text = State()
    url = State()

class AddLang(StatesGroup):
    lang = State()