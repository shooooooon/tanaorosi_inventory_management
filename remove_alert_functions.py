#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
アラート機能を削除するスクリプト
"""

import re

def remove_alert_functions_from_js():
    """JavaScriptファイルからアラート関連機能を削除"""
    js_file = 'src/static/app.js'
    
    with open(js_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # アラート関連の行を削除
    patterns_to_remove = [
        r'.*edit-alert-btn.*\n',
        r'.*toggleAlertEdit.*\n',
        r'.*saveAlertQuantity.*\n', 
        r'.*cancelAlertEdit.*\n',
        r'.*loadAlerts.*\n',
        r'.*updateAlertStatus.*\n',
        r'.*displayAlerts.*\n',
        r'.*alert-toggle.*\n',
        r'.*alert-nav.*\n',
        r'.*refreshAlerts.*\n'
    ]
    
    for pattern in patterns_to_remove:
        content = re.sub(pattern, '', content)
    
    # アラート関数の定義を削除（複数行）
    function_patterns = [
        r'function updateAlertStatus\([^}]+\}\n',
        r'function toggleAlertEdit\([^}]+\}\n', 
        r'async function saveAlertQuantity\([^}]+\}\n',
        r'function cancelAlertEdit\([^}]+\}\n',
        r'async function loadAlerts\(\)[^}]+\}\n',
        r'function displayAlerts\([^}]+\}\n'
    ]
    
    for pattern in function_patterns:
        content = re.sub(pattern, '', content, flags=re.DOTALL)
    
    # より詳細なパターンでアラート関連のブロックを削除
    alert_blocks = [
        # updateAlertStatus関数
        r'function updateAlertStatus\(row, isAlert\) \{[^}]*\}',
        # toggleAlertEdit関数  
        r'function toggleAlertEdit\(button\) \{[^}]*\}',
        # saveAlertQuantity関数
        r'async function saveAlertQuantity\(button\) \{[^}]*\}',
        # cancelAlertEdit関数
        r'function cancelAlertEdit\(button\) \{[^}]*\}', 
        # loadAlerts関数
        r'async function loadAlerts\(\) \{[^}]*\}',
        # displayAlerts関数
        r'function displayAlerts\(alerts\) \{[^}]*\}'
    ]
    
    for pattern in alert_blocks:
        content = re.sub(pattern, '', content, flags=re.DOTALL)
    
    with open(js_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("JavaScriptからアラート機能を削除しました")

def remove_alert_styles_from_css():
    """CSSファイルからアラート関連スタイルを削除"""
    css_file = 'src/static/styles.css'
    
    with open(css_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # アラート関連のCSSルールを削除
    alert_css_patterns = [
        r'\.alert-[^}]*\}',
        r'\.no-alerts[^}]*\}'
    ]
    
    for pattern in alert_css_patterns:
        content = re.sub(pattern, '', content, flags=re.DOTALL)
    
    with open(css_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("CSSからアラート関連スタイルを削除しました")

if __name__ == "__main__":
    remove_alert_functions_from_js()
    remove_alert_styles_from_css()
    print("アラート機能の削除が完了しました")