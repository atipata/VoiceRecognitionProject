from moviepy import VideoFileClip
# extract video to audio !!!
#-----------------------------------------

filename="videoplayback"
fileInputPath="tempVideo/"+filename+".mp4"
fileOutputPath="audio/"+filename+".wav"
video = VideoFileClip(fileInputPath)

# Extract audio
video.audio.write_audiofile(
    fileOutputPath,
    fps=16000,
    nbytes=2
)