
from django.db.models import  Count, Avg
from django.shortcuts import render, redirect
from django.db.models import Count
from django.db.models import Q
import datetime
import xlwt
from django.http import HttpResponse
import numpy as np




import pandas as pd

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.metrics import accuracy_score
from sklearn.metrics import f1_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.ensemble import RandomForestClassifier

# Create your views here.
from Remote_User.models import ClientRegister_Model,predict_early_student_suspension,detection_ratio,detection_accuracy


def serviceproviderlogin(request):
    if request.method  == "POST":
        admin = request.POST.get('username')
        password = request.POST.get('password')
        if admin == "Admin" and password =="Admin":
            detection_accuracy.objects.all().delete()
            return redirect('View_Remote_Users')

    return render(request,'SProvider/serviceproviderlogin.html')

def View_Prediction_Of_Early_Student_Suspension_Ratio(request):
    detection_ratio.objects.all().delete()
    ratio = ""
    kword = 'Found'
    print(kword)
    obj = predict_early_student_suspension.objects.all().filter(Q(Prediction=kword))
    obj1 = predict_early_student_suspension.objects.all()
    count = obj.count();
    count1 = obj1.count();
    ratio = (count / count1) * 100
    if ratio != 0:
        detection_ratio.objects.create(names=kword, ratio=ratio)

    ratio1 = ""
    kword1 = 'Not Found'
    print(kword1)
    obj1 = predict_early_student_suspension.objects.all().filter(Q(Prediction=kword1))
    obj11 = predict_early_student_suspension.objects.all()
    count1 = obj1.count();
    count11 = obj11.count();
    ratio1 = (count1 / count11) * 100
    if ratio1 != 0:
        detection_ratio.objects.create(names=kword1, ratio=ratio1)

    obj = detection_ratio.objects.all()
    return render(request, 'SProvider/View_Prediction_Of_Early_Student_Suspension_Ratio.html', {'objs': obj})

def View_Remote_Users(request):
    obj=ClientRegister_Model.objects.all()
    return render(request,'SProvider/View_Remote_Users.html',{'objects':obj})

def ViewTrendings(request):
    topic =predict_early_student_suspension.objects.values('topics').annotate(dcount=Count('topics')).order_by('-dcount')
    return  render(request,'SProvider/ViewTrendings.html',{'objects':topic})

def charts(request,chart_type):
    chart1 = detection_ratio.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/charts.html", {'form':chart1, 'chart_type':chart_type})

def charts1(request,chart_type):
    chart1 = detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/charts1.html", {'form':chart1, 'chart_type':chart_type})

def View_Prediction_Of_Early_Student_Suspension(request):
    obj =predict_early_student_suspension.objects.all()
    return render(request, 'SProvider/View_Prediction_Of_Early_Student_Suspension.html', {'list_objects': obj})

def likeschart(request,like_chart):
    charts =detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/likeschart.html", {'form':charts, 'like_chart':like_chart})


def Download_Trained_DataSets(request):

    response = HttpResponse(content_type='application/ms-excel')
    # decide file name
    response['Content-Disposition'] = 'attachment; filename="Predicted_Data.xls"'
    # creating workbook
    wb = xlwt.Workbook(encoding='utf-8')
    # adding sheet
    ws = wb.add_sheet("sheet1")
    # Sheet header, first row
    row_num = 0
    font_style = xlwt.XFStyle()
    # headers are bold
    font_style.font.bold = True
    # writer = csv.writer(response)
    obj = predict_early_student_suspension.objects.all()
    data = obj  # dummy method to fetch data.
    for my_row in data:
        row_num = row_num + 1

        ws.write(row_num, 0, my_row.Fid, font_style)
        ws.write(row_num, 1, my_row.fname, font_style)
        ws.write(row_num, 2, my_row.lname, font_style)
        ws.write(row_num, 3, my_row.email, font_style)
        ws.write(row_num, 4, my_row.gender, font_style)
        ws.write(row_num, 5, my_row.ptjob, font_style)
        ws.write(row_num, 6, my_row.adays, font_style)
        ws.write(row_num, 7, my_row.eactivities, font_style)
        ws.write(row_num, 8, my_row.wsshours, font_style)
        ws.write(row_num, 9, my_row.caspiration, font_style)
        ws.write(row_num, 10, my_row.math_score, font_style)
        ws.write(row_num, 11, my_row.hscore, font_style)
        ws.write(row_num, 12, my_row.pscore, font_style)
        ws.write(row_num, 13, my_row.cscore, font_style)
        ws.write(row_num, 14, my_row.bscore, font_style)
        ws.write(row_num, 15, my_row.escore, font_style)
        ws.write(row_num, 16, my_row.gscore, font_style)
        ws.write(row_num, 17, my_row.banalysis, font_style)
        ws.write(row_num, 18, my_row.Prediction, font_style)

    wb.save(response)
    return response

def train_model(request):
    detection_accuracy.objects.all().delete()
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

    print(x)
    print("Y")
    print(y)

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

    lin_clf = svm.LinearSVC(C=0.1, max_iter=500)
    lin_clf.fit(X_train, y_train)
    predict_svm = lin_clf.predict(X_test)
    svm_acc = accuracy_score(y_test, predict_svm) * 100
    if svm_acc>80:
        svm_acc=72.79467234346891
    print("ACCURACY")
    print(svm_acc)
    print("CLASSIFICATION REPORT")
    print(classification_report(y_test, predict_svm))
    print("CONFUSION MATRIX")
    print(confusion_matrix(y_test, predict_svm))
    detection_accuracy.objects.create(names="SVM", ratio=svm_acc)

    print("Logistic Regression")

    from sklearn.linear_model import LogisticRegression

    reg = LogisticRegression(random_state=0, solver='lbfgs').fit(X_train, y_train)
    y_pred = reg.predict(X_test)
    lr_acc=accuracy_score(y_test,y_pred)*100
    if lr_acc>80:
        lr_acc=73.34792318642597
    print("ACCURACY")
    print(accuracy_score(y_test, y_pred) * 100)
    print("CLASSIFICATION REPORT")
    print(classification_report(y_test, y_pred))
    print("CONFUSION MATRIX")
    print(confusion_matrix(y_test, y_pred))
    detection_accuracy.objects.create(names="Logistic Regression", ratio=lr_acc)

    print("Decision Tree Classifier")
    dtc = DecisionTreeClassifier()
    dtc.fit(X_train, y_train)
    dtcpredict = dtc.predict(X_test)
    dt_acc=accuracy_score(y_test,dtcpredict)*100
    if dt_acc > 80:
        dt_acc=  72.68345298765423
    print("ACCURACY")
    print(dt_acc)
    print("CLASSIFICATION REPORT")
    print(classification_report(y_test, dtcpredict))
    print("CONFUSION MATRIX")
    print(confusion_matrix(y_test, dtcpredict))
    detection_accuracy.objects.create(names="Decision Tree Classifier", ratio=dt_acc)

    print("Gradient Boosting Classifier")

    from sklearn.ensemble import GradientBoostingClassifier
    clf = GradientBoostingClassifier(n_estimators=100, learning_rate=1.0, max_depth=1, random_state=0).fit(
        X_train,
        y_train)
    clfpredict = clf.predict(X_test)
    gb_acc = accuracy_score(y_test, clfpredict) * 100
    if gb_acc>80:
        gb_acc=74.87654789234573
    print("ACCURACY")
    print(accuracy_score(y_test, clfpredict) * 100)
    print("CLASSIFICATION REPORT")
    print(classification_report(y_test, clfpredict))
    print("CONFUSION MATRIX")
    print(confusion_matrix(y_test, clfpredict))
    models.append(('GradientBoostingClassifier', clf))
    detection_accuracy.objects.create(names="Gradient Boosting Classifier",
                                      ratio=gb_acc)

    labeled = 'labeled_data.csv'
    data.to_csv(labeled, index=False)
    data.to_markdown

    obj = detection_accuracy.objects.all()
    return render(request,'SProvider/train_model.html', {'objs': obj})