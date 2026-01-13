#!/bin/bash

# API测试框架运行脚本

echo "=== API测试框架运行脚本 ==="
echo "当前目录: $(pwd)"
echo "Python版本: $(python --version)"
echo

# 创建必要的目录
mkdir -p reports/allure-results
mkdir -p reports/allure-report
mkdir -p reports/coverage
mkdir -p reports/html

# 检查依赖
echo "检查Python依赖..."
python -c "import pytest, requests, allure" 2>/dev/null || {
    echo "缺少依赖，正在安装..."
    pip install -r requirements.txt
}

# 清理之前的报告
echo "清理之前的测试结果..."
rm -rf reports/allure-results/* reports/coverage/* reports/html/*

# 运行测试
echo "开始运行API测试..."
echo "==============================================="

# 根据参数选择运行模式
case "${1:-all}" in
    "smoke")
        echo "运行冒烟测试..."
        python -m pytest tests/ -m smoke -v --alluredir=reports/allure-results --clean-alluredir
        ;;
    "integration")
        echo "运行集成测试..."
        python -m pytest tests/ -m integration -v --alluredir=reports/allure-results --clean-alluredir
        ;;
    "jsonplaceholder")
        echo "运行JSONPlaceholder API测试..."
        python -m pytest tests/test_jsonplaceholder.py -v --alluredir=reports/allure-results --clean-alluredir
        ;;
    "github")
        echo "运行GitHub API测试..."
        python -m pytest tests/test_github_api.py -v --alluredir=reports/allure-results --clean-alluredir
        ;;
    "coverage")
        echo "运行测试并生成覆盖率报告..."
        python -m pytest tests/ --cov=api_test_framework --cov-report=html:reports/coverage --cov-report=xml:reports/coverage.xml -v
        ;;
    "all")
        echo "运行所有测试..."
        python -m pytest tests/ --alluredir=reports/allure-results --clean-alluredir -v
        ;;
    *)
        echo "未知参数: $1"
        echo "可用参数: smoke, integration, jsonplaceholder, github, coverage, all"
        exit 1
        ;;
esac

echo "==============================================="
echo "测试执行完成！"

# 生成Allure报告
if [ -d "reports/allure-results" ] && [ "$(ls -A reports/allure-results)" ]; then
    echo "生成Allure报告..."
    
    # 检查allure是否安装
    if command -v allure >/dev/null 2>&1; then
        allure serve reports/allure-results -o reports/allure-report
        echo "Allure报告已生成在: reports/allure-report"
    else
        echo "Allure未安装，请手动安装: https://docs.qameta.io/allure/"
        echo "报告数据保存在: reports/allure-results"
    fi
else
    echo "没有生成测试结果，跳过报告生成"
fi

echo
echo "=== 测试完成 ==="
echo "HTML报告: reports/html/index.html"
echo "覆盖率报告: reports/coverage/index.html"
echo "Allure报告: reports/allure-report"