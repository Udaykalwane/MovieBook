from django.shortcuts import render, redirect, get_object_or_404
from .models import Customer,Movie,Like,Comment,Order
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .userAuth import userAuth
from .adminAuth import adminAuth
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
import razorpay
import random

client = razorpay.Client(
  auth=(settings.RAZORPAY_KEY_ID, 
  settings.RAZORPAY_KEY_SECRET)
)

def index(request):
  search_query = request.GET.get("search", "").strip()
  movieData = Movie.objects.filter(title__icontains=search_query) if search_query else Movie.objects.all()
  return render(request, "index.html", {
    "movieData": movieData,
    "search_query": search_query,
  })


def offers(request):
  email = request.session.get("email")
  userData = Customer.objects.filter(email=email).first() if email else None
  return render(request, "Offers.html", {"userData": userData})


def about(request):
  email = request.session.get("email")
  userData = Customer.objects.filter(email=email).first() if email else None
  return render(request, "About.html", {"userData": userData})


def contact(request):
  email = request.session.get("email")
  userData = Customer.objects.filter(email=email).first() if email else None
  return render(request, "Contact.html", {"userData": userData})

@userAuth
def mybooking(request):
  email = request.session.get('email')
  userData = Customer.objects.get(email=email)
  orderData = Order.objects.filter(user=userData).select_related('movie').order_by('-created_at')
  return render(request,"MyBooking.html",{"orderData":orderData,"userData": userData})




@adminAuth
def dashboard(request):
  adminData = Customer.objects.get(email=request.session.get("email"))
  if request.method == "POST":
    movie_id = request.POST.get("movieId")
    if movie_id:
      request.session["movieId"] = movie_id
      return redirect("/editMovie")

    title = request.POST.get("title")
    description = request.POST.get("description")
    price = request.POST.get("price")
    date = request.POST.get("date")
    time = request.POST.get("time")
    banner = request.FILES.get("banner")
    if not all([title, description, price, date, time]):
      messages.error(request, "Please complete all movie details.")
      return redirect("/dashboard")
    Movie(
      title=title,
      description=description,
      price=price,
      date=date,
      time=time,
      banner=banner
    ).save()
    messages.success(request, "Movie added successfully.")
    return redirect("/dashboard")

  movieData = Movie.objects.all()
  return render(request, "dashboard.html", {"adminData": adminData, "movieData": movieData})  

@adminAuth
def editMovie(request):
  movieData = get_object_or_404(Movie, id=request.session.get("movieId"))
  if request.method=="POST":
    title = request.POST.get("title")
    date = request.POST.get("date")
    time = request.POST.get("time")
    description = request.POST.get("description")
    banner = request.FILES.get("banner")
    movieData.title = title
    movieData.date = date
    movieData.time = time
    movieData.description = description
    if banner:
      movieData.banner = banner
    movieData.save()
    messages.error(request, "Movie Updated Successful")
    return redirect("/dashboard")
  return render(request,"editMovie.html",{"movieData":movieData})

def reg(request):
  if request.method == "POST":
    name = (request.POST.get("name") or "").strip()
    mobile = (request.POST.get("mobile") or "").strip()
    email = (request.POST.get("email") or "").strip()
    password = request.POST.get("pwd") or ""
    photo = request.FILES.get("photo")

    if not all([name, mobile, email, password]):
      messages.error(request, "Please complete all required fields.")
      return render(request, "reg.html")

    if len(password) < 8:
      messages.error(request, "Password must contain at least 8 characters.")
      return render(request, "reg.html")

    if Customer.objects.filter(email=email).exists():
      messages.error(request, "Email Already Registered")
      return redirect("/reg")

    if Customer.objects.filter(mobile=mobile).exists():
      messages.error(request, "Mobile number already registered.")
      return redirect("/reg")

    Customer(
      name=name,
      mobile=mobile,
      email=email,
      pwd=make_password(password),
      photo=photo
    ).save()
    messages.success(request, "Registration Successful")
    return redirect("/login")
  return render(request, "reg.html")

@userAuth
def editProfile(request):
  userData = Customer.objects.get(email=request.session['email'])
  if request.method == "POST":    
    name = request.POST.get("name")
    mobile = request.POST.get("mobile")
    email = request.POST.get("email")
    photo = request.FILES.get("photo")
    userData.name = name
    userData.mobile = mobile
    userData.email = email
    if photo:
      userData.photo = photo
    userData.save()
    request.session['email'] = email
    messages.success(request, "Profile Update Successful")
    return redirect("/home")
  return render(request, "editProfile.html",{"userData":userData})

def login(request):
  if request.method == "POST":
    email = (request.POST.get("email") or "").strip()
    pwd = request.POST.get("pwd") or ""
    if not email or not pwd:
      messages.error(request, "Please enter your email and password.")
      return render(request, "login.html")
    try:
      userData = Customer.objects.get(email=email)
      if check_password(pwd, userData.pwd) and userData.role=="user":
        request.session['email'] = userData.email
        request.session['role'] = userData.role
        request.session['user_id'] = userData.id
        messages.success(request, "Login Successs")
        return redirect("/home")
      elif check_password(pwd, userData.pwd) and userData.role=="admin":
        request.session['email'] = userData.email

        request.session['user_id'] = userData.id    
        request.session['role'] = userData.role  
        
        messages.success(request, "Login Successs")
        return redirect("/dashboard")
      else:
        messages.error(request, "Invalid password")
    except Customer.DoesNotExist:
      messages.error(request, "User not found")
  return render(request, "login.html")


def forgotPassword(request):
  if request.method == "POST":
    email = request.POST.get("email")
    try:
      userData = Customer.objects.get(email=email)
      otp = str(random.randint(100000, 999999))
      userData.otp = otp
      userData.save()
      send_mail(
        subject="Password Reset OTP",
        message=f"Your OTP is {otp}",
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[email],
        fail_silently=False
      )
      messages.success(request, "OTP sent to your email")
      return redirect('/verifyOtp')
    except:
      messages.error(request, "Email Not Registered")
  return render(request, "forgotPassword.html")

def verifyOtp(request):
  if request.method == "POST":
    otp = request.POST.get("otp")
    try:
      userData = Customer.objects.get(otp = otp)
      request.session['otp'] = otp
      if userData.otp==otp:
        messages.success(request, "Otp Verified")
      return redirect('/updatePassword')
    except:
      messages.error(request, "Enter Valid OTP")
  return render(request, "verifyOtp.html")

def updatePassword(request):
  if request.method == "POST":
    otp = request.session.get("otp")
    if not otp:
      messages.error(request, "Please verify your OTP first.")
      return redirect("/verifyOtp")

    try:
      userData = Customer.objects.get(otp=otp)
    except Customer.DoesNotExist:
      request.session.pop("otp", None)
      messages.error(request, "Your OTP is invalid. Please request a new one.")
      return redirect("/forgotPassword")

    pwd = request.POST.get("pwd", "")
    cpwd = request.POST.get("cpwd", "")
    if not pwd or pwd != cpwd:
      messages.error(request, "Passwords do not match.")
      return render(request, "updatePassword.html", status=400)

    userData.pwd = make_password(pwd)
    userData.otp = ""
    userData.save(update_fields=["pwd", "otp"])
    request.session.pop("otp", None)
    messages.success(request, "Password has been changed.")
    return redirect("/login")

  return render(request, "updatePassword.html")

@userAuth
def home(request):
    email = request.session.get('email')
    userData = Customer.objects.get(email=email)
    search_query = request.GET.get("search", "").strip()
    movieData = Movie.objects.filter(title__icontains=search_query) if search_query else Movie.objects.all()
    return render(request, "Home.html", {
        "userData": userData,
        "movieData": movieData,
        "search_query": search_query,
    })

@userAuth
def singlePage(request):
    email = request.session.get('email')
    userData = Customer.objects.get(email=email)
    # ALL ORDERS OF USER
    ticketData = Order.objects.filter(user_id=userData.id).select_related('movie')

    return render(request, "singlePage.html", {
        "userData": userData,
        "ticketData": ticketData
    })


@userAuth
def buy_now(request, movie_id):
  userData = Customer.objects.get(email=request.session.get('email'))
  movieData = get_object_or_404(Movie, id=movie_id)

  # Portfolio demo booking: no payment is processed or collected.
  order = Order.objects.create(
    movie=movieData,
    user=userData,
    amount=movieData.price,
    razorpay_order_id="",
    paid=False
  )
  return render(request, "success.html", {
    "movieData": movieData,
    "order": order,
    "demo_booking": True
  })

@userAuth
def payment_success(request):
  payment_id = request.GET.get('payment_id')
  order_id = request.GET.get('order_id')
  signature = request.GET.get('signature')
  if not all([payment_id, order_id, signature]):
    return render(request, "failed.html")

  userData = get_object_or_404(Customer, email=request.session.get('email'))
  order = get_object_or_404(
    Order,
    razorpay_order_id=order_id,
    user=userData
  )
  params_dict = {
    'razorpay_order_id': order_id,
    'razorpay_payment_id': payment_id,
    'razorpay_signature': signature
  }
  try:
    client.utility.verify_payment_signature(params_dict)
    order.razorpay_payment_id = payment_id
    order.paid = True
    order.save(update_fields=['razorpay_payment_id', 'paid'])
    return render(request, "success.html")
  except Exception:
    return render(request, "failed.html")

def logout(request):
  request.session.flush()
  return redirect("/login")