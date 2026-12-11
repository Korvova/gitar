# -*- coding: utf-8 -*-
# Платформа на четыре тележки из блока klepka2 («клёпка на две ленты», моторы лежат на боку): блок и его зеркальная пара.
# Слова владельца 11.12: «там будут не тросы, а ленты; ты, видимо, делал только один блок без отзеркаливания».
# Зеркало — относительно плоскости y = ZERK: дорожки тележек идут с ровным шагом 11,25 мм (0 / 11,25 / 22,5 / 33,75). Передние стенки блоков
# при этом заходят друг на друга на 0,8–2,3 мм: в настоящей детали это будет одна общая стенка (как общий столбик у klepka7).
# Запуск: python platforma_4_para.py <blok_lenta.npz> <blok_lenta_x2.npz>
import sys, numpy as np
Z = np.load(sys.argv[1], allow_pickle=False); IM = [str(x) for x in Z["imena"]]; ZERK = 16.875; arr = {}; imena = []; cveta = []; kols = []
for zerk in (False, True):
    for i, nm in enumerate(IM):
        v = Z["v%d" % i].astype(float).copy(); f = Z["f%d" % i].astype(int).copy()
        if zerk: v[:, 1] = 2 * ZERK - v[:, 1]; f = f[:, ::-1]
        k = len(imena); arr["v%d" % k] = v; arr["f%d" % k] = f; imena.append(nm + ("_zerk" if zerk else "")); cveta.append(Z["cveta"][i]); kols.append("блок 2 (зеркальный)" if zerk else "блок 1")
arr["imena"] = np.array(imena); arr["cveta"] = np.array(cveta); arr["kols"] = np.array(kols); np.savez_compressed(sys.argv[2], **arr)
vse = np.vstack([arr["v%d" % k] for k in range(len(imena))]); print("пара: объектов %d; x ±%.2f, y %.2f…%.2f (длина %.2f), z %.2f…%.2f" % (len(imena), np.abs(vse[:, 0]).max(), vse[:, 1].min(), vse[:, 1].max(), np.ptp(vse[:, 1]), vse[:, 2].min(), vse[:, 2].max()))
