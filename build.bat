pyinstaller --onefile --noconsole ^
--hidden-import=openai ^
--hidden-import=cv2 ^
--hidden-import=numpy ^
--hidden-import=pyaudio ^
--collect-all openai ^
--collect-all opencv-python ^
--collect-all numpy ^
--collect-all pyaudio ^
badminton_ai_pro.py
pause