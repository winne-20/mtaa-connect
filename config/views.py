from django.contrib import messages, auth
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.shortcuts import render, redirect

from services.models import Category,Service




def home(request):
    return render(request,'home.html')

def about(request):
    return render(request,'about.html')
def register(request):
    User=get_user_model()
    if request.method=='POST':
        username=request.POST.get('username')
        firstname=request.POST.get('first_name')
        lastname=request.POST.get('last_name')
        email=request.POST.get('email')
        password1=request.POST.get('password1')
        password2=request.POST.get('password2')
        role=request.POST.get('role')
        phone=request.POST.get('phone')
        address=request.POST.get('address')
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('register-home')
        if User.objects.filter(username=username).exists():
            messages.error(request,'Username already exists')
            return redirect('register-home')
        user=User.objects.create_user(
            username=username,
            first_name=firstname,
            last_name=lastname,
            email=email,
            password=password1,
            role=role,
            phone=phone,
            address=address
        )
        messages.success(request,'User Created Successfully')
        return redirect('login-home')
    return render(request,'register.html')
def explore(request):
    categories=Category.objects.all()
    services=Service.objects.filter(is_available=True)
    query = request.GET.get('q', '')
    if query:
        services=services.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )
    category_id=request.GET.get('category')
    if category_id:
        services=services.filter(category_id=category_id)
    return render(request,'explore.html',{
        'categories':categories,
        'services':services,
        'category_id':category_id
    })
def login(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        user= auth.authenticate(request, username=username, password=password)
        if user is not None:
            auth.login(request,user)
            return redirect('home')
        messages.error(request,'Invalid username or password.')

    return render(request,'login.html')