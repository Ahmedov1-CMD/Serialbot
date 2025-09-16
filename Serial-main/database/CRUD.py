from sqlalchemy import desc
from sqlalchemy.orm import joinedload

from database.models import User, State, Serial, Channels, Admins, Movie, Language

# ---------------------------------------- CREATE OR GET --------------------------------------------------
from database.models import Session


# ----------------------------------------------- CREATE -------------------------------------------------------------- #
def get_user(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        new_user = User(user_id=user_id)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        db.close()
        return False
    else:
        db.close()
        return True


def create_state(name):
    db = Session()
    new_state = State(name=name)
    db.add(new_state)
    db.commit()
    db.refresh(new_state)
    db.close()


def create_serial(state_id, name, album_url, lang_id):
    db = Session()
    lang = db.query(Language).filter_by(id=lang_id).first()
    state = db.query(State).filter_by(id=state_id).first()
    new_serial = Serial(state_id=state_id, name=name, album_url=album_url, state=state, lang_id=lang_id, language=lang)
    db.add(new_serial)
    db.commit()
    db.refresh(new_serial)
    db.close()


def create_admin(admin_id):
    db = Session()
    admin = db.query(Admins).filter_by(admin_id=admin_id).first()
    if admin:
        db.close()
        return False
    else:
        new_admin = Admins(admin_id=admin_id)
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        db.close()
        return True


def create_channel(channel_id):
    db = Session()
    channel = db.query(Channels).filter_by(channel_id=channel_id).first()
    if not channel:
        new_channel = Channels(channel_id=channel_id)
        db.add(new_channel)
        db.commit()
        db.refresh(new_channel)
        db.close()
        return True
    else:
        return False


def create_movie(serial_id, caption, file_id, post_id):
    db = Session()
    serial = db.query(Serial).filter_by(id=serial_id).first()

    new_movie = Movie(serial_id=serial_id, caption=caption, file_id=file_id,
                      post_id=post_id, serial=serial)
    db.add(new_movie)
    db.commit()
    db.refresh(new_movie)
    db.close()
    return new_movie


def create_language(lang):
    db = Session()
    new_lang = Language(lang=lang)
    db.add(new_lang)
    db.commit()
    db.refresh(new_lang)
    db.close()


# ----------------------------------------------- GET -------------------------------------------------------------- #
def get_movie(movie_id):
    db = Session()
    movie = db.query(Movie).filter_by(id=movie_id).first()
    db.close()
    return movie if movie else False


def get_all_state():
    db = Session()
    state = db.query(State).order_by(State.name).all()
    db.close()
    return state


def get_all_language():
    db = Session()
    lang = db.query(Language).order_by(Language.lang).all()
    db.close()
    return lang


def get_language(id):
    db = Session()
    lang = db.query(Language).filter_by(id=id).first()
    db.close()
    return lang


def get_state(state_id):
    db = Session()
    state = db.query(State).filter_by(id=state_id).first()
    db.close()
    return state if state else False


def get_serial(serial_id):
    db = Session()
    serial = db.query(Serial).filter_by(id=serial_id).first()
    db.close()
    return serial if serial else False


def get_all_serial():
    db = Session()
    serial = db.query(Serial).order_by(Serial.name).all()
    db.close()
    return serial


def get_serial_title(text):
    session = Session()
    kino = session.query(Serial).filter((Serial.clean_title).ilike(f"%{text}%")).all()
    session.close()
    return kino if kino else ''


def get_all_serial_dec():
    db = Session()
    serial = db.query(Serial).order_by(Serial.id.desc()).all()
    db.close()
    return serial


def get_state_all_serial(state_id):
    db = Session()
    state_serial = db.query(State).filter_by(id=state_id).first()
    all_state_serial = state_serial.serials
    db.close()
    return all_state_serial


def get_all_serial_movies(serial_id):
    db = Session()
    serial_movie = db.query(Serial).filter_by(id=serial_id).first()
    all_movie_serial = serial_movie.movies
    db.close()
    return all_movie_serial


def get_all_channels():
    db = Session()
    channel = db.query(Channels).all()
    db.close()
    return channel


def get_movie_count(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    movie_count = user.movie_count
    db.close()
    return movie_count


def get_referral_count(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    count = user.referral_count
    db.close()
    return count


def get_all_users(offset, limit):
    db = Session()
    users = db.query(User).offset(offset).limit(limit).all()
    return [user.user_id for user in users]


def get_serials_by_language(language_id):
    db = Session()
    try:
        language = db.query(Language).options(joinedload(Language.serials)).filter_by(
            id=language_id).first()  # Faqat bitta natija olinadi
        return language.serials if language else False

    finally:
        db.close()


def get_all_admins():
    db = Session()
    admins = db.query(Admins).all()
    db.close()
    return admins


def all_information_bot():
    db = Session()
    admins = db.query(Admins).count()
    channels = db.query(Channels).count()
    serials = db.query(Serial).count()
    state = db.query(State).count()
    lang = db.query(Language).count()
    users = db.query(User).count()
    all_videos = db.query(Movie).count()

    return f"*🧍‍♂️ Fodalanuchilar:* {users}\n* 📣 Kanallar:* {channels}\n🎬 *Serial:* {serials}\n🎬 *Videolar:* {all_videos}\n🌐 *Davlatlar:* {state}\n🌍 *Tarjima til:* {lang}\n👨🏻‍💻 *Admin:* {admins}"


# ------------------------------------------------------------------------------------------------------------------- #
# ----------------------------------------- UPDATE INFO ---------------------------------------------------------- #


def update_movie_count(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    user.movie_count += 1
    db.commit()
    db.close()


def update_referral_count(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    user.referral_count += 1
    db.commit()
    db.close()


def movie_count_zero(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    user.movie_count = 0
    db.commit()
    db.close()


def referral_count_zero(user_id):
    db = Session()
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user:
        db.close()
        return False
    user.referral_count = 0
    db.commit()
    db.close()


# ------------------------------------------------------------------------------------------------------------------- #
# ------------------------------------------------ DELETE ---------------------------------------------------------- #
def del_admin(admin_id):
    db = Session()
    admin = db.query(Admins).filter_by(id=admin_id).first()
    db.delete(admin)
    db.commit()
    db.close()


def del_channel(channel_id):
    db = Session()
    channel = db.query(Channels).filter_by(id=channel_id).first()
    db.delete(channel)
    db.commit()
    db.close()


def del_movie(movie_id):
    db = Session()
    movie = db.query(Movie).filter_by(id=movie_id).first()
    if movie:
        db.delete(movie)
        db.commit()
    db.close()


def del_state(state_id):
    db = Session()
    state = db.query(State).filter_by(id=state_id).first()
    db.delete(state)
    db.commit()
    db.close()


def del_serial(serial_id):
    db = Session()
    serial = db.query(Serial).filter_by(id=serial_id).first()
    db.delete(serial)
    db.commit()
    db.close()


def del_lang(lang_id):
    db = Session()
    lang = db.query(Language).filter_by(id=lang_id).first()
    db.delete(lang)
    db.commit()
    db.close()
