from flask_sqlalchemy import SQLAlchemy
import sqlalchemy as sa
import sqlalchemy.orm as so
from sqlalchemy import desc, null
from datetime import datetime, timezone, timedelta
db = SQLAlchemy()

class Profile(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    user_name: so.Mapped[str] = so.mapped_column(sa.String(50), unique=True, index=True)
    token: so.Mapped[list['Token']] = so.relationship(back_populates='profile_token')
    tracks: so.Mapped[list['Track']] = so.relationship(back_populates='profile_tracks')
    recommendation_cache: so.Mapped['RecommendationCache'] = so.relationship(back_populates='user', uselist=False)
    search_offset: so.Mapped[int] = so.mapped_column(default=0, nullable=False)
    playlist_offset: so.Mapped[int] = so.mapped_column(default=0, nullable=False)
    
    def __repr__(self):
        return '<User {}>'.format(self.user_name)

class Track(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    track_id: so.Mapped[str] = so.mapped_column(sa.String(40))
    artist_id: so.Mapped[str] = so.mapped_column(sa.String(40))
    track_played_date: so.Mapped[datetime] = so.mapped_column(index=True)
    track_name: so.Mapped[str] = so.mapped_column(sa.String(100))
    user_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(Profile.id), index=True)
    profile_tracks: so.Mapped[Profile] = so.relationship(back_populates='tracks')

    def __repr__(self):
        return f"user_id : {self.user_id} | track_added_date : {self.track_played_date} | track_name : {self.track_name} | artist_id : {self.artist_id} track_id : {self.track_id}\n"

class Token(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    access_token: so.Mapped[str] = so.mapped_column(sa.String(100), unique=True)
    refresh_token: so.Mapped[str] = so.mapped_column(sa.String(100), unique=True)
    expires_in: so.Mapped[int] = so.mapped_column(sa.Integer)
    user_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(Profile.id), index=True)
    profile_token: so.Mapped[Profile] = so.relationship(back_populates='token')

    def __repr__(self):
        return '<Token {}>'.format(self.access_token)

class RecommendationCache(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    user_id: so.Mapped[int] = so.mapped_column(sa.ForeignKey(Profile.id), index=True, nullable=False)
    cached_at: so.Mapped[datetime] = so.mapped_column(
        sa.DateTime(timezone=True), 
        default=lambda: datetime.now(timezone.utc), 
        index=True)
    recommendations: so.Mapped[dict] = so.mapped_column(sa.JSON)
    user: so.Mapped[Profile] = so.relationship(back_populates="recommendation_cache")
