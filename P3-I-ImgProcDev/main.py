import cv2

import recipe
import cv_util
import img_proc
import matplotlib.pyplot as plt

# NGは5/14の2:04～2:14
# OKはその24時間前（たぶん）
video_path = r"\\mars.pbo.konicaminolta.jp\public\media\20250527_横山_PM_L1動画\NG.mp4"
# recipe_path = r"\\mars.pbo.konicaminolta.jp\public\media\20250527_横山_PM_L1動画\T機入OSクリップ位置.json"
recipe_path = r"T機入OSクリップ位置.json"

# 動画読み込み
video = cv2.VideoCapture(video_path)
if (not video.isOpened):
    print("動画読み込みエラー")
    exit

# レシピ読み込み
rcp = recipe.Recipe(recipe_path)

# 画像処理クラスの設定
w = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))
if (rcp.recipe["IsCrop"]):
    cr = cv_util.Rect(rcp.recipe["CropRect"])
    w = cr.w
    h = cr.h
proc = img_proc.ImgProc(w, h, rcp.recipe["OffsetImagePath"])

# results_1 = []
# results_10 = []

# diff_num = 10
# results_list = [[] for _ in range(diff_num)]

# フレーム間隔変化
diff_frames = list(range(1, 16))
diff_num = len(diff_frames)
results_list = [[] for _ in range(diff_num)]

fps = video.get(cv2.CAP_PROP_FPS)
max_frames = int(fps * 30)  # n秒分のフレーム数
frame_count = 0

# 差分計算用の過去画像リスト
prev_imgs = []

while True:
    success, img = video.read()
    if not success or img is None or img.size == 0:
        break
    dst, result = proc.proc(img, rcp.recipe, True, diff_frames)
    if result is not None and len(result) > 0:
        for i in range(len(diff_frames)):
            if i < len(result):
                results_list[i].append(result[i])
            else:
                results_list[i].append(0)
        # 画像上に値を表示（省略可）
    else:
        for i in range(len(diff_frames)):
            results_list[i].append(0)

    # 画像上に値を表示
    dst = img.copy()
    for i, r in enumerate(result):
        hh = 60 + (30 * i)
        text = "{:.1f}".format(r)
        cv2.putText(dst, text, (10, hh), cv2.FONT_HERSHEY_PLAIN, 2, (0, 0, 255), 2)

    cv2.imshow("window name", dst)
    if cv2.waitKey(100) & 0xFF == ord('q'):
        break

    # 1から10までの差分
    # if (not success or img.size == 0):
    #     # 読み出し失敗
    #     break
    # else:
    #     dst, result = proc.proc(img, rcp.recipe, True)
    #     if (result is not None and len(result) > 0):
    #         for i in range(diff_num):
    #             if i < len(result):
    #                 results_list[i].append(result[i])
    #             else:
    #                 results_list[i].append(0)
    #         for i, r in enumerate(result):
    #             hh = 60 + (30 * i)
    #             text = "{:.1f}".format(r)
    #             cv2.putText(dst, text, (10, hh), cv2.FONT_HERSHEY_PLAIN, 2, (0, 0, 255), 2)
    #     else:
    #         for i in range(diff_num):
    #             results_list[i].append(0)
    #     cv2.imshow("window name", dst)
    #     if cv2.waitKey(100) & 0xFF == ord('q'):
    #         break

    # 1と10だけ差分        
    # else:
    #     # 読み出し成功
    #     # 画像処理
    #     dst, result = proc.proc(img, rcp.recipe, True)
    #     if (result is not None and len(result) > 0):
    #         results_1.append(result[0])
    #         results_10.append(result[1])
    #         # 結果を画像上に出力
    #         for i, r in enumerate(result):
    #             hh = 60 + (30 * i)
    #             text = "{:.1f}".format(r)
    #             cv2.putText(dst, text, (10, hh), cv2.FONT_HERSHEY_PLAIN, 2, (0, 0, 255), 2)
    #     else:
    #         results_1.append(0) 
    #         results_10.append(0)   
    #     # ウィンドウ表示
    #     cv2.imshow("window name", dst)
    #     # この辺のコードを変えてキー入力でコマ送りにしたり
    #     if cv2.waitKey(100) & 0xFF == ord('q'):
    #         break
    
    frame_count += 1
    if frame_count >= max_frames:
        break

# 時間軸リストを作成
time_axis = [ i / fps for i in range(len(results_list[0]))]

for i in range(diff_num):
    plt.plot(time_axis, [v + i * 15000 for v in results_list[i]], label=f"{diff_frames[i]}-frame diff")
# 1から10
# for i in range(diff_num):
#     plt.plot(time_axis, [v + i * 15000 for v in results_list[i]], label=f"{i+1}-frame diff (+{i*15000})")
# 1と10
# plt.plot(time_axis, results_1, label="1-frame diff")
# plt.plot(time_axis, [v + 15000 for v in results_10], label="10-frame diff (+15000 offset)")
plt.xlabel("Time[sec]")
plt.ylabel("Result Value")
plt.title("1-15 frame diff")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.show()

cv2.destroyWindow("window name")
video.release()
