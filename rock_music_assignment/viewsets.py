from typing import Any

from rest_framework import views, viewsets

from .filters import AlbumFilter, ArtistFilter, TrackFilter
from .models import Album, Artist, Track, Playlist
from .serializers import AlbumSerializer, ArtistSerializer, TrackSerializer, PlaylistSerializer


class BaseAPIView(views.APIView):
    lookup_field = "uuid"
    lookup_url_kwarg = "uuid"


class ReadOnlyModelViewSet(BaseAPIView, viewsets.ReadOnlyModelViewSet):
    pass


class ArtistViewSet(ReadOnlyModelViewSet):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer
    filterset_class = ArtistFilter


class AlbumViewSet(ReadOnlyModelViewSet):
    queryset = Album.objects.all()
    serializer_class = AlbumSerializer
    filterset_class = AlbumFilter

    def get_queryset(self) -> Any:
        queryset = super().get_queryset()
        return queryset.select_related("artist").prefetch_related("tracks")


class TrackViewSet(ReadOnlyModelViewSet):
    queryset = Track.objects.all()
    serializer_class = TrackSerializer
    filterset_class = TrackFilter

    def get_queryset(self) -> Any:
        queryset = super().get_queryset()
        return queryset.select_related("album", "album__artist")

class PlaylistViewSet(BaseAPIView, viewsets.ModelViewSet):
    queryset = Playlist.objects.all()
    serializer_class = PlaylistSerializer

    def get_queryset(self) -> Any:
        queryset = super().get_queryset()
        return queryset.prefetch_related("tracks")
