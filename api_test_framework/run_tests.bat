@echo off
chcp 65001 >nul

echo === API测试框架运行脚本 ===
echo 当前目录: %CD%
echo Python版本:
python --version
echo.

REM 创建必要的目录
if not exist reports\allure-results mkdir reports\allure-results
if not exist reports\allure-report mkdir reports\allure-report
if not exist reports\coverage mkdir reports\coverage
if not exist reports\html mkdir reports\html

REM 检查依赖
echo 检查Python依赖...
python -c "import pytest, requests, allure" >nul 2>&1
if errorlevel 1 (
    echo 缺少依赖，正在安装...
    pip install -r requirements.txt
)

REM 清理之前的报告
echo 清理之前的测试结果...
if exist reports\allure-results rd /s /q reports\allure-results
if exist reports\coverage rd /s /q reports\coverage
if exist reports\html rd /s /q reports\html

mkdir reports\allure-results
mkdir reports\coverage
mkdir reports\html

REM 运行测试
echo 开始运行API测试...
echo ===============================================

REM 根据参数选择运行模式
set "TEST_TYPE=%1"
if "%TEST_TYPE%"=="" set "TEST_TYPE=all"

if "%TEST_TYPE%"=="smoke" (
    echo 运行冒烟测试...
    python -m pytest tests/ -m smoke -v --alluredir=reports\allure-results --clean-alluredir
) else if "%TEST_TYPE%"=="integration" (
    echo 运行集成测试...
    python -m pytest tests/ -m integration -v --alluredir=reports\allure-results --clean-alluredir
) else if "%TEST_TYPE%"=="jsonplaceholder" (
    echo 运行JSONPlaceholder API测试...
    python -m pytest tests\test_jsonplaceholder.py -v --alluredir=reports\allure-results --clean-alluredir
) else if "%TEST_TYPE%"=="github" (
    echo 运行GitHub API测试...
    python -m pytest tests\test_github_api.py -v --alluredir=reports\allure-results --clean-alluredir
) else if "%TEST_TYPE%"=="coverage" (
    echo 运行测试并生成覆盖率报告...
    python -m pytest tests/ --cov=api_test_framework --cov-report=html:reports\coverage --cov-report=xml:reports\coverage.xml -v
) else if "%TEST_TYPE%"=="all" (
    echo 运行所有测试...
    python -m pytest tests/ --alluredir=reports\allure-results --clean-alluredir -v
) else (
    echo 未知参数: %TEST_TYPE%
    echo 可用参数: smoke, integration, jsonplaceholder, github, coverage, all
    exit /b 1
)

echo ===============================================
echo 测试执行完成！

REM 生成Allure报告
if exist reports\allure-results (
    echo 生成Allure报告...
    
    REM 检查allure是否安装
    where allure >nul 2>&1
    if not errorlevel 1 (
        echo 正在生成Allure报告...
        allure generate reports\allure-results -o reports\allure-report
        echo Allure报告已生成在: reports\allure-report
    ) else (
        echo Allure未安装，请手动安装: https://docs.qameta.io/allure/
        echo 报告数据保存在: reports\allure-results
    )
) else (
    echo 没有生成测试结果，跳过报告生成
)

echo.
echo === 测试完成 ===
echo HTML报告: reports\html\index.html
echo 覆盖率报告: reports\coverage\index.html
echo Allure报告: reports\allure-report

pause