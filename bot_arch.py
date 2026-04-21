"""
Архитектура бота (telegram, max, ...) на вебхуках

Юзер что-то пишет боту - апдейт - прилетает на вебхук сервера, дальше магия


Арх бота

Флоу
- юзер вызывает команду
- бот прислал заказ с кнопками, юзер жмёт на кнопку

=> Нажатие кнопки не всегда продолжает флоу/может прервать флоу и начать его заново

=> Есть флоу, есть шаг

А отправка заказа - это что? Да тоже флоу

У флоу может быть состояние, может не быть
Так у флоу отправки заказа нет состояния
А у флоу активации точки есть состояние

Ещё состояние можно назвать процессом

Флоу отправки заказа
def run(update: Command | Text | Callback):
  order_txt = ...
  actions= ...
  self.bot_repo.send_msg(order_txt, keyb=actions)

Флоу деактивации точки
def run():
  state = ActivateVenueState/Process.get_or_create(chat_id, bot_type)

  if not state.venue: return self.ask_for_venue.do()
  if not state.problem: return self.ask_for_prob.do()

  self.activate_venue.do(venue, problem)

Обработка текстовых сообщений
- чекам есть ли стейт (хотя все же процесс)


class MaxWebHook(FlaskApiHandler):
  def post(self):
    update = self.max_update_parse.do(self.req.json)

  if update.type == "cb":
    cb_handlers.get(update.cb).do(update)
  if update.type == "cmd":
    cmd_handlers.get(update.cb).do(update)

class SetVenueCb:
  def do(upd):
    proc = self.proc_repo.get(chat_id)
    venue = self.venue_repo.get(venue_id)
    proc.venue = venue
    proc.continue(upd)

class DeactivateVenueProc(BotProc):
  def continue():
    # Флоу деактивации точки

class BotProc:
  venue_key = ...
  prob = ...

class ProcTextHand:
  def do():
    proc = self.proc_repo.get(chat_id, bot_type)
    if not proc: ...
    proc.continue(upd)

"""
import dataclasses
import enum


class BotUpdateType(enum.StrEnum):
    message = enum.auto()
    command = enum.auto()
    # Нажатие на кнопку
    callback = enum.auto()


@dataclasses.dataclass()
class BotUpdate:
    """То, что прилетает в вебхук, единица взаимодействия юзера с ботом: сообщение, нажатие на кнопку, команда"""
    # Айди юзера / группы
    chat_id: str
    # Сообщение / нажатие на кнопку / команда / ...
    update_type: BotUpdateType
    # Является ли чат группой или юзер общается с ботом в лс
    is_group: bool
    # Является ли сообщение юзера ответом на сообщение бота
    # Важно: нужно проверять, что реплай адресован боту
    is_reply_to_bot: bool
    # Содержимое апдейта
    message: str
    command: str
    callback_data: str


class BotWebHook:
    def post(self):
        update: BotUpdate = self.parse_update_from_json()

        self.process_update(update)

        # Всегда отдаем 200, иначе бот будет спамить вебхук
        return "ok"

    def parse_update_from_json(self) -> BotUpdate:
        ...

    def process_update(self, update: BotUpdate):
        ProcessBotUpdate().do(update)


class ProcessBotUpdate:
    def do(self, update: BotUpdate):
        if not self.is_processable(update):
            return

        # Если получили команду, то начинаем процесс.
        # Если были процессы ранее, то все равно начинаем заново.
        if update.update_type == BotUpdateType.command:
            self.start_process(update)
        else:
            # Иначе получили сообщение или нажатие на кнопку.
            # Значит процесс уже начали, продолжаем его, обрабатывая новый апдейт.
            process = self.process_repo.get_current(update.chat_id)
            if process:
                self.continue_process(process, update)
            else:
                # Если не нашли процесс для чата, значит и команду не начинали, значит говорим что "Не пон".
                self.bot_repo.send_message("Не пон")

    def is_processable(self, update: BotUpdate) -> bool:
        if update.is_group:
            if update.update_type == BotUpdateType.message:
                # Если чел пишет сообщение в группе, то игнорим обычные сообщения (иначе бот будет отвечать на все)
                # Так что нам нужны только реплаи
                return update.is_reply_to_bot
        return True
