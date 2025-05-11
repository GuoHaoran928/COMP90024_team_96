#!/bin/sh
set -e

# 将 requirements.txt 中列出的所有包安装到当前目录
pip3 install -r requirements.txt -t .