from django.http import HttpResponse
from django.shortcuts import render,redirect, get_object_or_404
from .models import User, Restaurant,Item,Cart,Order

# Create your views here.
def index(request):
    return render(request, "index.html")

def open_signin(request):
    return render(request, 'signin.html')

def open_signup(request):
    return render(request, 'signup.html')

def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')

        if User.objects.filter(email=email).exists():
          return HttpResponse(
        "This email is already registered. Please use a different email."
    )

        user = User(username=username, password=password, email=email, mobile=mobile, address=address)
        user.save()
        
        return render(request, "signin.html") 
        #return HttpResponse("Sign up successful data saved")
    else:
        return HttpResponse("Invalid response")

def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

    try:
        User.objects.get(username = username, password = password)
        if username == 'admin':
            return render(request, 'admin_home.html')
        else:
            restaurantList = Restaurant.objects.all()
            return render(request, 'customer_home.html',{"restaurantList" : restaurantList, "username" : username})

    except User.DoesNotExist:
        return render(request, 'fail.html')
    
def open_add_restaurant(request):
    return render(request, 'add_restaurant.html')

    
def add_restaurant(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')
        
        try:
            Restaurant.objects.get(name = name)
            return HttpResponse("Duplicate restaurant!")
            
        except:
            Restaurant.objects.create(
                name = name,
                picture = picture,
                cuisine = cuisine,
                rating = rating,
            )
    return HttpResponse("Successfully added")
    #return render(request, 'admin_home.html')

def open_show_restaurant(request):
    restaurantList = Restaurant.objects.all()
    return render(request, 'show_restaurants.html',{"restaurantList" : restaurantList})

def open_update_restaurant(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    return render(request, 'update_restaurant.html', {"restaurant" : restaurant})

def update_restaurant(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        picture = request.POST.get('picture')
        cuisine = request.POST.get('cuisine')
        rating = request.POST.get('rating')
        
        restaurant.name = name
        restaurant.picture = picture
        restaurant.cuisine = cuisine
        restaurant.rating = rating

        restaurant.save()

    restaurantList = Restaurant.objects.all()
    return render(request, 'show_restaurants.html',{"restaurantList" : restaurantList})

def delete_restaurant(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    restaurant.delete()

    restaurantList = Restaurant.objects.all()
    return render(request, 'show_restaurants.html',{"restaurantList" : restaurantList})

def open_update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    itemList = restaurant.items.all()
    #itemList = Item.objects.all()
    return render(request, 'update_menu.html',{"itemList" : itemList, "restaurant" : restaurant})

def update_menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        vegeterian = request.POST.get('vegeterian') == 'on'
        picture = request.POST.get('picture')
        
        try:
            Item.objects.get(name = name)
            return HttpResponse("Duplicate item!")
        except:
            Item.objects.create(
                restaurant = restaurant,
                name = name,
                description = description,
                price = price,
                vegeterian = vegeterian,
                picture = picture,
            )
    return render(request, 'admin_home.html')

def view_menu(request, restaurant_id, username):
    restaurant = Restaurant.objects.get(id = restaurant_id)
    itemList = restaurant.items.all()
    #itemList = Item.objects.all()
    return render(request, 'customer_menu.html'
                  ,{"itemList" : itemList,
                     "restaurant" : restaurant, 
                     "username":username})

def add_to_cart(request, item_id, username):
    user = User.objects.get(username=username)
    item = Item.objects.get(id=item_id)

    cart_item, created = Cart.objects.get_or_create(
        user=user,
        item=item
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('view_menu', item.restaurant.id, username)


def view_cart(request, username):
    user = User.objects.get(username=username)
    cartItems = Cart.objects.filter(user=user)

    total = sum(c.item.price * c.quantity for c in cartItems)

    return render(
        request,
        'cart.html',
        {
            "cartItems": cartItems,
            "total": total,
            "username": username
        }
    )

def delete_menu(request, item_id):
    item = Item.objects.get(id=item_id)
    restaurant_id = item.restaurant.id

    item.delete()

    # redirect back to menu (you need username here)
    return redirect('open_show_restaurant')


def remove_cart(request, cart_id, username):
    cart_item = Cart.objects.get(id=cart_id)
    cart_item.delete()

    return redirect('view_cart', username)

def checkout(request, username):
    user = User.objects.get(username=username)
    cartItems = Cart.objects.filter(user=user)

    if not cartItems.exists():
        return HttpResponse("Cart is empty")

    total = sum(c.item.price * c.quantity for c in cartItems)

    # Create order (demo payment success)
    Order.objects.create(
        user=user,
        total_amount=total
    )

    # Clear cart after order
    cartItems.delete()

    return redirect('order_success', username)

def order_success(request, username):
    return render(request, 'order_success.html', {"username": username})
