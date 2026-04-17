from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from .forms import PostForm
from .models import User,Post,Profile
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required


def like(request,postid):
    post = Post.objects.get(pk=postid)
    user = request.user
    
    if request.user.is_authenticated:

        # Return email contents
        if request.method == "GET":
            
            
            post.likes.add(request.user) 
            post.save()
           
            if request.user in post.likes.all():
                post.liked = True
                total_likes = post.likes.all().count()      
         
                return JsonResponse({"liked":post.liked,"total_likes":total_likes})
        # elif request.method == "PUT":
        #     data = json.loads(request.body)
   
    return JsonResponse({"message": "Like added!"})

def unlike(request,postid):
    post = Post.objects.get(pk=postid)
    user = request.user
    
    if request.user.is_authenticated:

        # Return email contents
        if request.method == "GET":
            
            
            post.likes.remove(request.user) 
            
            # if not post.likes.filter(request.user):
            # print(f"like status, {post.liked}")
            if request.user not in post.likes.all():
                post.liked = False   
                total_likes = post.likes.all().count()      
                return JsonResponse({"liked":post.liked,"total_likes":total_likes})
        # elif request.method == "PUT":
        #     data = json.loads(request.body)
   
    return JsonResponse({"message": "Like removed!"})

def index(request):
    postform = PostForm()     
    all_posts = Post.objects.all().order_by('-creation_date')
    already_liked = False

    if request.method=="POST":
        if "add_new_post" in request.POST:
            postform=PostForm(request.POST)
            if postform.is_valid():
                valid_post_data = postform.cleaned_data
                newpost = Post(user=request.user,content=valid_post_data["content"])
                newpost.save()
                return HttpResponseRedirect(reverse("index"))

    for post in all_posts:
        if request.user in post.likes.all():
            post.liked = True
        else:
            # print(f"User has not liked the post {post.id}")
            post.liked = False


    return render(request, "network/index.html",{
        "all_posts":all_posts,
        "postform":postform,
    })

@login_required
def profile(request,profile_user):
    username= User.objects.get(username=profile_user)
    
    if not Profile.objects.filter(user=username).exists():
        new_profile = Profile(user=username)
        new_profile.save()
   
    user_posts = Post.objects.filter(user=username).order_by('-creation_date')
    profile = Profile.objects.get(user=username)
    follows = profile.following.count()
    followers = username.followers.all().count()
   
    
    if request.method == "POST":
        if "follow-btn" in request.POST:
            if not Profile.objects.filter(user=request.user).exists():
                new_follower_profile = Profile(user=request.user)
                new_follower_profile.save()
                
            thefollower = User.objects.get(username=request.user)
            followerprofile = Profile.objects.get(user=thefollower)
            followerprofile.following.add(username)
                       

        if "unfollow-btn" in request.POST:
            thefollower = User.objects.get(username=request.user)
            followerprofile = Profile.objects.get(user=thefollower)
            followerprofile.following.remove(username)
         
          
        return HttpResponseRedirect(reverse('profile',args={profile_user:username}))
            

    hasfollower = False
    profileowner = False

    if request.user.is_authenticated:
        if Profile.objects.filter(user=request.user).exists():
            followerprofile = Profile.objects.get(user=request.user)
            hasfollower = followerprofile.following.filter(id=username.id).exists()

        if request.user.username == profile_user:
            profileowner = True
        
    
    return render(request,"network/profile.html",{
        "profile_user":profile_user,
        "profile":profile,
        "followers":followers,
        "follows":follows,
        "hasfollower":hasfollower,
        "user_posts":user_posts,
        "profileowner":profileowner,
    })

def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
