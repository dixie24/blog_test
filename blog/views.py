from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import get_object_or_404


from .models import Post, Comment
from .serializers import PostListSerializer, PostDetailSerializer, CommentSerializer
from .permissions import IsOwnerOrReadOnly


# Список и создание постов
class PostListCreateView(generics.ListCreateAPIView):
    queryset = Post.objects.all().order_by('-created_at')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PostListSerializer
        return PostDetailSerializer


    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if user.is_anonymous:
            return qs.filter(is_published=True)
        return qs


    def perform_create(self, serializer):
        serializer.save(author=self.request.user)




class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    permission_classes = [IsOwnerOrReadOnly]


    def get_serializer_class(self):
        return PostDetailSerializer


    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_anonymous:
            return qs.filter(is_published=True)
        return qs


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


    def get_queryset(self):
        post_id = self.kwargs['post_pk']
        qs = Comment.objects.filter(post_id=post_id).order_by('created_at')
        if self.request.user.is_anonymous:
            return qs.filter(is_approved=True)
        return qs


    def perform_create(self, serializer):
        post = get_object_or_404(Post, pk=self.kwargs['post_pk'])
        serializer.save(author=self.request.user, post=post)




class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsOwnerOrReadOnly]