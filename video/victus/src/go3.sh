mkdir -p out4; node comp.js out4 "" 0 1640 > r3.log 2>&1; cat r3.log; ls out4 | wc -l
ffmpeg -v error -y -framerate 30 -i out4/%04d.jpg -i mix.m4a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 17 -maxrate 7.2M -bufsize 14M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart -shortest reel4_part.mp4; ls -la reel4_part.mp4
ffmpeg -v error -i reel4_part.mp4 -f null - && mv reel4_part.mp4 HP-Victus-ULTRABOOK-v2.mp4 && ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration:format=size -of csv HP-Victus-ULTRABOOK-v2.mp4
ffmpeg -v error -y -framerate 30 -i out4/%04d.jpg -vf "select='not(mod(n-20\,39))',scale=170:-1,tile=14x3" -fps_mode vfr -frames:v 1 sheet4.jpg
echo DONE
