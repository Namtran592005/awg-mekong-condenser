"""Xuất STL từng cụm để dựng GIF xoay (chạy: cad run _export_parts.py).

Sau khi chạy, export từng document ra STL:
  cad model export <id> ..\\out\\parts\\<ten>.stl
"""
from cad import model

from condenser_awg import (
    condenser_core_shape, demister_shape, drip_tray_shape, housing_shape,
    intake_duct_shape, precooler_shape,
)


@model
def part_intake_duct():
    return intake_duct_shape()


@model
def part_housing():
    return housing_shape()


@model
def part_precooler():
    return precooler_shape()


@model
def part_demister():
    return demister_shape()


@model
def part_drip_tray():
    return drip_tray_shape()


@model
def part_core():
    return condenser_core_shape()


if __name__ == "__main__":
    part_intake_duct()
    part_housing()
    part_precooler()
    part_demister()
    part_drip_tray()
    part_core()
