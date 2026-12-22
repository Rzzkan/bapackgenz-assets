"""Setelan suara pilihan Aditya (22 Des 2026): suara Studio Iapetus yang disetel.
Pakai: buat teks di Studio Teman Seller (generate_speech, voice Iapetus), unduh, lalu
python3 src/suara_studio.py masukan.wav hasil.mp3"""
import subprocess, sys
AF=("rubberband=tempo=1.000:pitch=1.088:formant=preserved:pitchq=quality,"
    "firequalizer=gain_entry='entry(139,-5.2);entry(203,-3.6);entry(271,-0.4);entry(345,0.4);entry(424,0.6);entry(509,3.4);entry(601,5.9);entry(700,4.9);entry(806,2.6);entry(920,2.3);entry(1043,2.3);entry(1175,2.7);entry(1317,4.4);entry(1470,3.8);entry(1635,1.8);entry(1812,2.6);entry(2002,5.0);entry(2207,6.4);entry(2427,4.6);entry(2664,-0.8);entry(2919,-5.6);entry(3194,-6.9);entry(3489,-6.6);entry(3807,-7.1);entry(4148,-6.0);entry(4516,-2.0);entry(4911,-2.2);entry(5337,-8.2);entry(5795,-11.3);entry(6287,-11.3);entry(6817,-11.3);entry(7387,-11.3)',"
    "highpass=f=70,loudnorm=I=-16:TP=-1.5,aresample=24000")
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[1],'-af',AF,sys.argv[2]],check=True)
