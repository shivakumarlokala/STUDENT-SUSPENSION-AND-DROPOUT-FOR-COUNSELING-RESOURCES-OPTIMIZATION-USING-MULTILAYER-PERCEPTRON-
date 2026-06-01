from django.db import models

# Create your models here.
from django.db.models import CASCADE


class ClientRegister_Model(models.Model):
    username = models.CharField(max_length=30)
    email = models.EmailField(max_length=30)
    password = models.CharField(max_length=10)
    phoneno = models.CharField(max_length=10)
    country = models.CharField(max_length=30)
    state = models.CharField(max_length=30)
    city = models.CharField(max_length=30)
    address= models.CharField(max_length=300)
    gender= models.CharField(max_length=30)


class predict_early_student_suspension(models.Model):

    Fid= models.CharField(max_length=3000)
    fname= models.CharField(max_length=3000)
    lname= models.CharField(max_length=3000)
    email= models.CharField(max_length=3000)
    gender= models.CharField(max_length=3000)
    ptjob= models.CharField(max_length=3000)
    adays= models.CharField(max_length=3000)
    eactivities= models.CharField(max_length=3000)
    wsshours= models.CharField(max_length=3000)
    caspiration= models.CharField(max_length=3000)
    math_score= models.CharField(max_length=3000)
    hscore= models.CharField(max_length=3000)
    pscore= models.CharField(max_length=3000)
    cscore= models.CharField(max_length=3000)
    bscore= models.CharField(max_length=3000)
    escore= models.CharField(max_length=3000)
    gscore= models.CharField(max_length=3000)
    banalysis= models.CharField(max_length=3000)
    Prediction= models.CharField(max_length=3000)

class detection_accuracy(models.Model):

    names = models.CharField(max_length=300)
    ratio = models.CharField(max_length=300)

class detection_ratio(models.Model):

    names = models.CharField(max_length=300)
    ratio = models.CharField(max_length=300)



