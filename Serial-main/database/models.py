import re

from sqlalchemy import Column, String, Integer, BigInteger, Boolean, create_engine, ForeignKey, TEXT
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, validates, object_session

Base = declarative_base()
engine = create_engine('postgresql+psycopg2://postgres:0502@localhost/serial')
Session = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger)
    referral_count = Column(Integer, default=0)
    movie_count = Column(Integer, default=0)


class Serial(Base):
    __tablename__ = 'serial'
    id = Column(Integer, primary_key=True, autoincrement=True)
    lang_id = Column(BigInteger, ForeignKey('language.id'), nullable=True)
    state_id = Column(BigInteger, ForeignKey('state.id'), nullable=False)
    name = Column(String)
    clean_title = Column(String)
    album_url = Column(String)
    state = relationship('State', back_populates='serials')
    movies = relationship('Movie', back_populates='serial')
    language = relationship('Language', back_populates='serials')

    @staticmethod
    def clean_text(text):
        cleaned = re.sub(r'[^\w\s]', '', text, flags=re.UNICODE)
        print(cleaned)
        return cleaned.lower()

    @validates('name')
    def update_clean_title(self, key, value):
        print(value)
        print(self.clean_title)
        self.clean_title = self.clean_text(value)
        print(self.clean_title)
        return value


class State(Base):
    __tablename__ = 'state'
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    serials = relationship('Serial', back_populates='state')


class Language(Base):
    __tablename__ = 'language'
    id = Column(Integer, primary_key=True, autoincrement=True)
    lang = Column(String(100))
    serials = relationship('Serial', back_populates='language')


class Movie(Base):
    __tablename__ = 'movie'
    id = Column(Integer, primary_key=True, autoincrement=True)
    serial_id = Column(BigInteger, ForeignKey('serial.id'), nullable=False)
    caption = Column(TEXT)
    file_id = Column(String(255))
    post_id = Column(BigInteger)
    serial = relationship('Serial', back_populates='movies')


class Channels(Base):
    __tablename__ = 'channels'
    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_id = Column(BigInteger)


class Admins(Base):
    __tablename__ = 'admins'
    id = Column(Integer, primary_key=True, autoincrement=True)
    admin_id = Column(BigInteger)
