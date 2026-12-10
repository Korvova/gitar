# -*- coding: utf-8 -*-
# ГЛАДКИЕ НАКЛАДКИ: сплайновая поверхность через сетку точек — считается здесь, во FreeCAD передаются готовые полюса и узлы.
# Встроенная интерполяция FreeCAD (BSplineSurface.interpolate) через точки проходит, но в крайних ячейках сетки уходит на 4–5 мм
# (плохие условия на краях). Здесь — обычный бикубический сплайн с условием «не узел» на краях, параметры — по средней длине хорд.
import numpy as np
from scipy.interpolate import make_interp_spline, BSpline


def splajn(G, xu=None, xv=None):
    """сетка точек (nu, nv, 3) → полюса и узлы бикубической поверхности, проходящей через все точки.
    xu, xv — параметры станций и рядов; если не заданы — по средней длине хорд. Внутренней поверхности накладки даются параметры
    наружной: тогда у обеих одни и те же узлы, и торцевые грани между ними строятся точно по общим краям."""
    G = np.asarray(G, float)
    if xu is None: du = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); xu = np.r_[0, np.cumsum(du)]; xu /= xu[-1]
    if xv is None: dv = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0); xv = np.r_[0, np.cumsum(dv)]; xv /= xv[-1]
    sv = make_interp_spline(xv, np.moveaxis(G, 1, 0), k=3); su = make_interp_spline(xu, np.moveaxis(sv.c, 0, 1), k=3)                   # сначала вдоль рядов, потом вдоль станций
    km = lambda t: np.unique(np.round(t, 13), return_counts=True); uk, um = km(su.t); vk, vm = km(sv.t)
    return dict(P=su.c, uk=uk, um=um.astype(int), vk=vk, vm=vm.astype(int), tu=su.t, tv=sv.t, xu=xu, xv=xv)


def znachenie(S, u, v):
    """точки поверхности в узлах прямоугольной сетки параметров u × v"""
    A = BSpline(S["tu"], S["P"], 3)(np.atleast_1d(u)); return BSpline(S["tv"], np.moveaxis(A, 1, 0), 3)(np.atleast_1d(v)).transpose(1, 0, 2)


def proverka(G, S):
    """насколько поверхность уходит от точек и «гуляет» между ними: (ошибка в точках, уход в серединах ячеек от среднего четырёх углов, длина кривых к длине ломаных)"""
    Q = znachenie(S, S["xu"], S["xv"]); e0 = float(np.linalg.norm(Q - G, axis=2).max()); um = 0.5 * (S["xu"][1:] + S["xu"][:-1]); vm = 0.5 * (S["xv"][1:] + S["xv"][:-1])
    M = znachenie(S, um, vm); C = 0.25 * (G[1:, 1:] + G[:-1, 1:] + G[1:, :-1] + G[:-1, :-1]); e1 = float(np.linalg.norm(M - C, axis=2).max())
    uu = np.linspace(0, 1, 8 * len(S["xu"])); R = znachenie(S, uu, S["xv"][::4]); lr = np.linalg.norm(np.diff(R, axis=0), axis=2).sum(0) / np.linalg.norm(np.diff(G[:, ::4], axis=0), axis=2).sum(0)
    vv = np.linspace(0, 1, 8 * len(S["xv"])); R = znachenie(S, S["xu"][::4], vv); ls = np.linalg.norm(np.diff(R, axis=1), axis=2).sum(1) / np.linalg.norm(np.diff(G[::4], axis=1), axis=2).sum(1)
    return e0, e1, float(max(lr.max(), ls.max()))
