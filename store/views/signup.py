from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.views import View


class Signup(View):

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('homepage')
        return render(request, 'signup.html')

    def post(self, request):
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        context = {
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'phone': phone,
        }

        if not first_name or not email or not password:
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'signup.html', context)

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'signup.html', context)

        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, 'signup.html', context)

        if User.objects.filter(username=email).exists():
            messages.error(request, 'An account with this email already exists.')
            return render(request, 'signup.html', context)

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

        # store.signals creates the Customer profile automatically; we just
        # attach the phone number here.
        profile = user.customer_profile
        profile.phone = phone
        profile.save()

        auth_login(request, user)
        messages.success(request, f'Welcome, {first_name}! Your account has been created.')
        return redirect('homepage')
