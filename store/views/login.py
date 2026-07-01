from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.shortcuts import render, redirect
from django.views import View


class Login(View):

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('homepage')
        return render(request, 'login.html')

    def post(self, request):
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            auth_login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            return redirect(next_url or 'homepage')

        messages.error(request, 'Invalid email or password.')
        return render(request, 'login.html', {'email': email})


def logout(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('homepage')
