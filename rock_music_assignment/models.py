from typing import Any, Tuple, Union, Dict
from uuid import uuid4, UUID

from django.db import models
from django.urls import reverse
from django.utils.translation import gettext as _
from django.core.exceptions import ValidationError

class UUIDManager(models.Manager):
    def get_by_natural_key(self, uuid: str) -> Any:
        return self.get(uuid=uuid)


class UUIDModel(models.Model):
    uuid = models.UUIDField(verbose_name="UUID", default=uuid4, unique=True)  # type: ignore
    objects = UUIDManager()  # type: ignore

    class Meta:
        abstract = True

    def natural_key(self) -> Tuple[Union[str, int], ...]:
        return (self.uuid,)


class Artist(UUIDModel):
    name = models.CharField(max_length=100, help_text=_("The artist name"))  # type: ignore

    class Meta:
        ordering = ("name",)
        indexes = (models.Index(fields=("name",)),)

    def __str__(self) -> str:
        return str(self.name)

    def get_absolute_url(self) -> str:
        return str(
            reverse(
                "admin:rock_music_assignment_artist_change",
                kwargs={"object_id": self.pk},
            )
        )


class Album(UUIDModel):
    name = models.CharField(max_length=100, help_text=_("The album name"))  # type: ignore
    year = models.PositiveSmallIntegerField(  # type: ignore
        help_text=_("The year the album was released")
    )
    artist = models.ForeignKey(  # type: ignore
        Artist,
        help_text=_("The artist that produced the album"),
        related_name="albums",
        on_delete=models.CASCADE,
    )

    class Meta:
        ordering = ("artist", "year", "name")
        indexes = (models.Index(fields=("artist", "year", "name")),)

    def __str__(self) -> str:
        return str(self.name)

    def get_absolute_url(self) -> str:
        return str(
            reverse(
                "admin:rock_music_assignment_album_change",
                kwargs={"object_id": self.pk},
            )
        )


class Track(UUIDModel):
    name = models.CharField(max_length=100, help_text=_("The track name"))  # type: ignore
    album = models.ForeignKey(  # type: ignore
        Album,
        help_text=_("The album this track appears on"),
        related_name="tracks",
        on_delete=models.CASCADE,
    )
    number = models.PositiveSmallIntegerField(  # type: ignore
        help_text=_("The track number on the album")
    )

    class Meta:
        ordering = ("number", "name")
        indexes = (models.Index(fields=("number", "name")),)
        constraints = (
            models.UniqueConstraint(
                fields=("album", "number"), name="unique_album_number"
            ),
        )

    def __str__(self) -> str:
        return str(self.name)

    def get_absolute_url(self) -> str:
        return str(
            reverse(
                "admin:rock_music_assignment_track_change",
                kwargs={"object_id": self.pk},
            )
        )


class Playlist(UUIDModel):
    name = models.CharField(max_length=100, help_text=_("The playlist name"))
    tracks = models.ManyToManyField(Track, help_text=_("The tracks in a playlist"), through="PlaylistTrack")

    @property
    def track_count(self):
        return self.tracks.count()
    
    def add_track(self, track: Track) -> None:
        track_count = self.track_count
        PlaylistTrack.objects.create(
            playlist=self,
            track=track,
            track_order=track_count+1
        )

    def reorder_track(self, track_orders: Dict) -> None:
        track_uuids = [UUID(track_order_id) for track_order_id in track_orders.keys()]
        playlist_tracks = PlaylistTrack.objects.filter(track__uuid__in=track_uuids)
        update_playlist_tracks = []

        for playlist_track in playlist_tracks:
            playlist_track.track_order = track_orders[playlist_track.id]
            update_playlist_tracks.append(playlist_track)
            print(playlist_track.values())
        PlaylistTrack.objects.bulk_update(update_playlist_tracks, ["track_order"])


class PlaylistTrack(UUIDModel):
    playlist = models.ForeignKey(
        Playlist, related_name="playlist", help_text=_("The playlist"), on_delete=models.CASCADE
    )
    track = models.ForeignKey(
        Track, related_name="track", help_text=_("The track belonging to the playlist"), on_delete=models.CASCADE
    )
    track_order = models.PositiveIntegerField(help_text=_("Order of the track in the playlist"))

    class Meta:
        ordering = ("track_order",)
        indexes = (models.Index(fields=("track_order",)),)
        constraints = (
            models.UniqueConstraint(
                fields=("playlist", "track"), name="unique_track",
            ),
        )
    
    def clean(self):
        if self.playlist.track_count == 100:
            raise ValidationError(message="Playlist can have atmost 100 tracks")
        return super().clean()

    def save(self, *, force_insert = False, force_update = False, using = None, update_fields = None):
        self.full_clean()
        return super().save(force_insert=force_insert, force_update=force_update, using=using, update_fields=update_fields)
