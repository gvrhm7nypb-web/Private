# build.sh FRAMES_DIR MIX_WAV OUT_MP4
ffmpeg -v error -y -framerate 30 -i $1/%04d.jpg -i $2 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 22 -maxrate 12M -bufsize 24M -preset medium -c:a aac -b:a 192k -t 23.7 -movflags +faststart $3
