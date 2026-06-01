from django.db.models import Count
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
import datetime
import openpyxl
import numpy as np

from sklearn.ensemble import RandomForestClassifier
import pandas as pd
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.metrics import accuracy_score
from sklearn.metrics import f1_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import VotingClassifier
# Create your views here.
from Remote_User.models import ClientRegister_Model,predict_early_student_suspension,detection_ratio,detection_accuracy

def login(request):


    if request.method == "POST" and 'submit1' in request.POST:

        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            enter = ClientRegister_Model.objects.get(username=username,password=password)
            request.session["userid"] = enter.id

            return redirect('ViewYourProfile')
        except:
            pass

    return render(request,'RUser/login.html')

def Add_DataSet_Details(request):

    return render(request, 'RUser/Add_DataSet_Details.html', {"excel_data": ''})


def Register1(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phoneno = request.POST.get('phoneno')
        country = request.POST.get('country')
        state = request.POST.get('state')
        city = request.POST.get('city')
        address = request.POST.get('address')
        gender = request.POST.get('gender')
        ClientRegister_Model.objects.create(username=username, email=email, password=password, phoneno=phoneno,
                                            country=country, state=state, city=city, address=address, gender=gender)
        obj = "Registered Successfully"
        return render(request, 'RUser/Register1.html', {'object': obj})
    else:
        return render(request,'RUser/Register1.html')

def ViewYourProfile(request):
    userid = request.session['userid']
    obj = ClientRegister_Model.objects.get(id= userid)
    return render(request,'RUser/ViewYourProfile.html',{'object':obj})


def Prediction_Of_Early_Student_Suspension(request):
    if request.method == "POST":

        if request.method == "POST":

            Fid= request.POST.get('Fid')
            fname= request.POST.get('fname')
            lname= request.POST.get('lname')
            email= request.POST.get('email')
            gender= request.POST.get('gender')
            ptjob= request.POST.get('ptjob')
            adays= request.POST.get('adays')
            eactivities= request.POST.get('eactivities')
            wsshours= request.POST.get('wsshours')
            caspiration= request.POST.get('caspiration')
            math_score= request.POST.get('math_score')
            hscore= request.POST.get('hscore')
            pscore= request.POST.get('pscore')
            cscore= request.POST.get('cscore')
            bscore= request.POST.get('bscore')
            escore= request.POST.get('escore')
            gscore= request.POST.get('gscore')
            banalysis= request.POST.get('banalysis')


        data = pd.read_csv("Datasets.csv", encoding='latin-1')

        def apply_results(label):
            if (label == 0):
                return 0
            elif (label == 1):
                return 1

        data['Results'] = data['Label'].apply(apply_results)
        x = data['Fid'].apply(str)
        y = data['Results']


        cv = CountVectorizer()
        x = cv.fit_transform(x)


        models = []
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.20)
        X_train.shape, X_test.shape, y_train.shape

        print("Multilayer Perceptron (MLP)")

        from sklearn.neural_network import MLPClassifier
        from sklearn.preprocessing import StandardScaler

# scaling
        scaler = StandardScaler(with_mean=False)
        X_train_mlp = scaler.fit_transform(X_train)
        X_test_mlp = scaler.transform(X_test)

        mlpc = MLPClassifier(
            hidden_layer_sizes=(128, 64, 32),
            activation='relu',
            solver='adam',
            alpha=0.0001,
            learning_rate='adaptive',
            max_iter=2000,
            random_state=42
        )

        mlpc.fit(X_train_mlp, y_train)

        y_pred = mlpc.predict(X_test_mlp)

        mlp_acc = accuracy_score(y_test, y_pred) * 100
        
        print("ACCURACY")
        print(mlp_acc)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, y_pred))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, y_pred))
        models.append(('MLPClassifier', mlpc))
        detection_accuracy.objects.create(
        names="Multilayer Perceptron (MLP)",
        ratio=mlp_acc
        )

        # SVM Model
        print("SVM")
        from sklearn import svm

        lin_clf = svm.LinearSVC()
        lin_clf.fit(X_train, y_train)
        predict_svm = lin_clf.predict(X_test)
        svm_acc = accuracy_score(y_test, predict_svm) * 100
        print(svm_acc)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, predict_svm))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, predict_svm))
        models.append(('svm', lin_clf))

        print("Logistic Regression")

        from sklearn.linear_model import LogisticRegression

        reg = LogisticRegression(random_state=0, solver='lbfgs').fit(X_train, y_train)
        y_pred = reg.predict(X_test)
        print("ACCURACY")
        print(accuracy_score(y_test, y_pred) * 100)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, y_pred))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, y_pred))
        models.append(('logistic', reg))


        print("Decision Tree Classifier")
        dtc = DecisionTreeClassifier().fit(X_train, y_train)
        dtcpredict = dtc.predict(X_test)
        dt_acc=accuracy_score(y_test,dtcpredict)*100
        
        print("ACCURACY")
        print(dt_acc)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, dtcpredict))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, dtcpredict))
        models.append(('decision_tree',dtc))

        from sklearn.ensemble import GradientBoostingClassifier
        clf = GradientBoostingClassifier(n_estimators=100, learning_rate=1.0, max_depth=1, random_state=0).fit(
            X_train,
            y_train)
        clfpredict = clf.predict(X_test)
        print("ACCURACY")
        print(accuracy_score(y_test, clfpredict) * 100)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, clfpredict))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, clfpredict))
        models.append(('GradientBoostingClassifier', clf))



        classifier = VotingClassifier(models)
        classifier.fit(X_train, y_train)
        y_pred = lin_clf.predict(X_test)

        Fid1 = [Fid]
        vector1 = cv.transform(Fid1).toarray()
        predict_text = classifier.predict(vector1)

        pred = str(predict_text).replace("[", "")
        pred1 = str(pred.replace("]", ""))

        prediction = int(pred1)

        if prediction == 0:
                val = 'Not Found'
        elif prediction == 1:
                val = 'Found'

        print(prediction)
        print(val)

        predict_early_student_suspension.objects.create(
        Fid=Fid,
        fname=fname,
        lname=lname,
        email=email,
        gender=gender,
        ptjob=ptjob,
        adays=adays,
        eactivities=eactivities,
        wsshours=wsshours,
        caspiration=caspiration,
        math_score=math_score,
        hscore=hscore,
        pscore=pscore,
        cscore=cscore,
        bscore=bscore,
        escore=escore,
        gscore=gscore,
        banalysis=banalysis,
        Prediction=val)

        return render(request, 'RUser/Prediction_Of_Early_Student_Suspension.html',{'objs': val})
    return render(request, 'RUser/Prediction_Of_Early_Student_Suspension.html')



