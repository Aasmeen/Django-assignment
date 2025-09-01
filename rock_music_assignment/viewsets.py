from typing import Any

from rest_framework import views, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework import status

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
    
    @action(methods=['post'], detail=True, url_name="addtrack")
    def addtrack(self, request: Request, uuid=None, **krwargs) -> Response:
        playlist = self.get_object()
        track_id = request.data["track_id"]
        track = Track.objects.get(uuid=track_id)
        try:
            playlist.add_track(track)
            return Response(data="Track added successfully", status=status.HTTP_200_OK)
        except Exception as e:
            # for now returning general response but can be divided on the basis of error
            return Response(data="Track was not added", status=status.HTTP_200_OK)
    
    @action(methods=['post'], detail=True, url_name="reordertrack")
    def reordertrack(self, request: Request, uuid=None, **krwargs) -> Response:
        playlist = self.get_object()
        track_ordering = request.data["track_ordering"]
        try:
            playlist.reorder_track(track_ordering)
            return Response(data="Track ordered successfully", status=status.HTTP_200_OK)
        except Exception as e:
            # for now returning general response but can be divided on the basis of error
            return Response(data="Track was not ordered", status=status.HTTP_200_OK)
