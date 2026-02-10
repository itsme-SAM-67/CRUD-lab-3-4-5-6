from django.shortcuts import get_object_or_404, render, redirect
from .forms import BootstrapLoginForm, CommentForm, PostForm
from .models import Post, Comment
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponse
from django.contrib import messages
from django.template.loader import render_to_string

def home(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'main/home.html', {'posts': posts})

def post_list(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'main/post_list.html', {'posts': posts})

#Read post details - anyone can read
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.all().order_by('-created_at')  # newest first

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to comment.")
            return redirect('login')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, "Comment added successfully!")
            # AJAX response
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                html = render_to_string('main/_comments.html', {'comments': post.comments.all(), 'user': request.user})
                return HttpResponse(html)
            
            messages.success(request, "Comment added successfully!")
            return redirect('post_detail', pk=post.pk)
    else:
        form = CommentForm()

    return render(request, 'main/post_detail.html', {
        'post': post,
        'comments': comments,
        'form': form
    })

#Create new post - only owner can create
@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Post created successfully!")
            return redirect('post_list')
    else:
        form = PostForm()
    return render(request, 'main/post_form.html', {'form': form})

# Edit post - only owner can edit
@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return HttpResponseForbidden("You cannot edit this post.")
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect('home')
    else:
        form = PostForm(instance=post)
    return render(request, 'main/post_form.html', {'form': form})

# Delete post - only owner can delete
@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if post.author != request.user:
        return HttpResponseForbidden("You cannot delete this post.")
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted successfully!")
        return redirect('home')
    return render(request, 'main/post_confirm_delete.html', {'post': post})

#comments views
@login_required
def comment_edit(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        messages.error(request, "You cannot edit this comment.")
        return redirect('post_detail', pk=comment.post.pk)

    if request.method == "POST":
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, "Comment updated successfully!")
            return redirect('post_detail', pk=comment.post.pk)
    else:
        form = CommentForm(instance=comment)

    return render(request, 'main/comment_edit.html', {'form': form})

@login_required
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    if comment.author != request.user:
        messages.error(request, "You cannot delete this comment.")
    else:
        comment.delete()
        messages.success(request, "Comment deleted successfully!")
    return redirect('post_detail', pk=comment.post.pk)



class UserLoginView(LoginView):
    template_name = 'main/login.html'
    authentication_form = BootstrapLoginForm


class UserLogoutView(LogoutView):
    pass