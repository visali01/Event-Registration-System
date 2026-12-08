from django.shortcuts import render
from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes
)
from rest_framework.authentication import TokenAuthentication
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate

from .models import Event, Registration
from .serializers import EventSerializer, RegistrationSerializer, UserSerializer


# USER SIGNUP
@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = UserSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "Account created successfully"},
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# USER LOGIN
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(username=username, password=password)

    if user:
        token, created = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})

    return Response(
        {"error": "Invalid username or password"},
        status=status.HTTP_401_UNAUTHORIZED
    )


# VIEW ALL EVENTS
@api_view(['GET'])
@permission_classes([AllowAny])
def event_list(request):
    events = Event.objects.all()
    serializer = EventSerializer(events, many=True)
    return Response(serializer.data)


# VIEW EVENT DETAILS
@api_view(['GET'])
@permission_classes([AllowAny])
def event_detail(request, id):
    try:
        event = Event.objects.get(id=id)
    except Event.DoesNotExist:
        return Response(
            {"error": "Event not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = EventSerializer(event)
    return Response(serializer.data)


# REGISTER FOR AN EVENT
@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def register_event(request):
    event_id = request.data.get('event')

    try:
        event = Event.objects.get(id=event_id)
    except (Event.DoesNotExist, ValueError, TypeError):
        return Response(
            {"error": "Invalid event"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if Registration.objects.filter(user=request.user, event=event).exists():
        return Response(
            {"error": "Already registered"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if Registration.objects.filter(event=event).count() >= event.max_participants:
        return Response(
            {"error": "Event is full"},
            status=status.HTTP_400_BAD_REQUEST
        )

    registration = Registration.objects.create(
        user=request.user,
        event=event
    )

    serializer = RegistrationSerializer(registration)

    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED
    )


# VIEW MY REGISTRATIONS
@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def my_registrations(request):
    registrations = Registration.objects.filter(user=request.user)
    serializer = RegistrationSerializer(registrations, many=True)

    return Response(serializer.data)


# CANCEL REGISTRATION
@api_view(['DELETE'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def cancel_registration(request, id):
    try:
        registration = Registration.objects.get(
            id=id,
            user=request.user
        )
    except Registration.DoesNotExist:
        return Response(
            {"error": "Registration not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    registration.delete()

    return Response(
        {"message": "Registration cancelled successfully"},
        status=status.HTTP_200_OK
    )
def home(request):
    return render(request, 'eventapp/index.html')    