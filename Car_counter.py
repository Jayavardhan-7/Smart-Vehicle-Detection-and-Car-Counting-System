"""
This is the basic code for all kind of object detection projects...
"""

import torch.cuda
from ultralytics import YOLO
import cv2
import cvzone
from sort import *
import numpy as np
###################
classNames = ["person", "bicycle", "car", "motorbike", "aeroplane", "bus", "train", "truck", "boat",
              "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
              "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
              "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", "kite", "baseball bat",
              "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle", "wine glass", "cup",
              "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange", "broccoli",
              "carrot", "hot dog", "pizza", "donut", "cake", "chair", "sofa", "pottedplant", "bed",
              "diningtable", "toilet", "tvmonitor", "laptop", "mouse", "remote", "keyboard", "cell phone",
              "microwave", "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors",
              "teddy bear", "hair drier", "toothbrush"
              ]
######################## these are the class name of the model can be detected.....


cap=cv2.VideoCapture("../media/cars.mp4")
cap.set(3,1280)
cap.set(4,720)
# model=YOLO("yolo-weights/yolov8n.pt") it is an nono version we are now using an large version( > )
model=YOLO("../yolo-weights/yolov8l.pt")
tracker=Sort(max_age=20,min_hits=3,iou_threshold=0.3)#So, if you increase max_age, trackers will be kept alive for longer periods without a match
print(torch.cuda.is_available()) # checks the gpu working or not.....
mask=cv2.imread("../media/mask-950x480.png")
limits=[400,297,673,297] # limits of line
total_count=[]

while True:
    Success,img=cap.read()
    imgRegion=cv2.bitwise_and(img,mask)
    graphics = cv2.imread("../media/graphics.png",cv2.IMREAD_UNCHANGED)
    img=cvzone.overlayPNG(img,graphics,(0,0))

    results=model(imgRegion,stream=True) # so that we could ge this area of cars
    detections=np.empty((0,5)) # for tracker
    for r in results:
        boxes=r.boxes
        for box in boxes:
            x1,y1,x2,y2=box.xyxy[0]
            x1, y1, x2, y2=map(int,(x1,y1,x2,y2))
            # print(x1,y1,x2,y2)
            # cv2.rectangle(img,(x1,y1),(x2,y2),(0,255,0),3)
            # we can also use the cvzone corner rect fun for better rectangles
            # it an format of x1,y1,w,h
            w,h=x2-x1,y2-y1
            # cvzone.cornerRect(img,(x1,y1,w,h)) # here we can also change the color of the rect...
            # to get the confindence values:-
            conf=round(float(box.conf[0]),2)
            # print(conf)
            # cv2.putText(img,f"{conf}",(x1,y1),cv2.FONT_HERSHEY_SIMPLEX,3,(255,0,0),3)
            # or we can also use cvzone for better text

            # class name
            cls = int(box.cls[0])
            current_cls=classNames[cls]
            if current_cls=="car" or current_cls == "truck" or current_cls == "bus" \
                    or current_cls == "motorbike"   and conf>=0.3:
                # cvzone.cornerRect(img,(x1,y1,w,h),l=9,rt=5)
                # cvzone.putTextRect(img,f"{classNames[cls]} {conf}",(max(0,x1),max(35,y1)),scale=0.6, thickness=1, offset=3) # see here the values dont go away if the x,y <0,0
                current_Array=np.array([x1,y1,x2,y2,conf])
                detections=np.vstack((detections,current_Array))
    result_tracker=tracker.update(detections)
    cv2.line(img, (limits[0], limits[1]), (limits[2], limits[3]), (255, 0, 255), 5)
    for result in result_tracker:
        x1,y1,x2,y2,Id=result # id:- these are the current id or no of vechiles in the current frame.
        print(result)
        x1, y1, x2, y2 = map(int, (x1, y1, x2, y2))
        w, h = x2 - x1, y2 - y1
        cvzone.cornerRect(img, (x1, y1, w, h), l=9, rt=5)
        cvzone.putTextRect(img, str(int(Id)), (max(0, x1), max(35, y1)), scale=2, thickness=3,
                           offset=10)
        #finding the center of the box
        cx,cy=x1+w//2,y1+h//2
        cv2.circle(img,(cx,cy),5,(255,0,255),cv2.FILLED)
        if limits[0]<cx<limits[2] and limits[1]-20<cy<limits[3]+20: #This helps to count the no of cars
            if total_count.count(Id)==0:
                total_count.append(Id)


    cv2.putText(img,str(len(total_count)),(255,100),cv2.FONT_HERSHEY_PLAIN,5,(50,50,255),8)
    cv2.imshow("image",img)
    # cv2.imshow("Image Region",imgRegion)
    if cv2.waitKey(1) & 0xFF==ord("s"):
        break