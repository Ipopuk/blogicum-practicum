"""Publication feeds and owner-restricted editing operations."""
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, UserForm
from .models import Category, Comment, Post, User


def publication_filter():
    """Evaluate publication time afresh for every request."""
    return Q(is_published=True,
             category__is_published=True,
             pub_date__lte=timezone.now())


def post_queryset():
    """Fetch displayed relations and comment counts without N+1 queries."""
    return Post.objects.select_related(
        'author',
        'category',
        'location',
    ).annotate(comment_count=Count('comments')).order_by('-pub_date')


def accessible_posts(user):
    """Allow an author to inspect their own unpublished posts."""
    condition = publication_filter()
    if user.is_authenticated:
        condition |= Q(author=user)
    return post_queryset().filter(condition)


def page(request, queryset):
    return Paginator(queryset, POSTS_BY_PAGE).get_page(request.GET.get('page'))


def index(request):
    posts = post_queryset().filter(publication_filter())
    return render(request, 'blog/index.html',
                  {'page_obj': page(request, posts)})


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True,
    )
    posts = post_queryset().filter(publication_filter(), category=category)
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': page(request, posts),
    })


def profile(request, username):
    profile_user = get_object_or_404(User, username=username)
    posts = post_queryset().filter(author=profile_user)
    if request.user != profile_user:
        posts = posts.filter(publication_filter())
    return render(request, 'blog/profile.html', {
        'profile': profile_user,
        'page_obj': page(request, posts),
    })


def detail_context(post, form=None):
    return {
        'post': post,
        'form': form if form is not None else CommentForm(),
        'comments':
        post.comments.select_related('author').order_by('created_at'),
    }


def post_detail(request, post_id):
    post = get_object_or_404(accessible_posts(request.user), pk=post_id)
    return render(request, 'blog/detail.html', detail_context(post))


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html',
                  {'form': PostForm(instance=post)})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(accessible_posts(request.user), pk=post_id)
    form = CommentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/detail.html', detail_context(post, form))


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
        author=request.user,
    )
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'form': form,
        'comment': comment
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id,
        author=request.user,
    )
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})


@login_required
def edit_profile(request):
    form = UserForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})
