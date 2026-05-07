Cut a video in however many parts you need, it will be lossless

 You need:
 -Python installed in your computer 
 -ffmpeg installed in "C:\ffmpeg\" (you can edit this)

 How to use:
 In the command line: 
 Split into 4 equal parts
    python divide.py video.mp4 4
    
  Cut at specific timestamps (MM:SS or HH:MM:SS or raw seconds)
    python divide.py video.mp4 --cuts 00:30 01:45 03:00
    
  Mix of formats works too
    python divide.py video.mp4 --cuts 90 3:30 1:02:15
