#!/usr/bin/env python3
"""
测试子评论功能的脚本
"""

import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.append(str(Path(__file__).parent))

from data import data_manager
from schema import Thread, Comment

def test_nested_comments():
    """测试子评论功能"""
    print("测试子评论功能...")
    
    # 创建测试数据
    thread = Thread(
        url="https://x.com/test",
        content="测试推文内容",
        keyword="测试",
        user_name="测试用户",
        user_home="https://x.com/testuser",
        has_video=False,
        has_image=False
    )
    
    # 插入推文
    thread_id = data_manager.insert_thread(thread)
    print(f"插入推文，ID: {thread_id}")
    
    # 创建一级评论
    comment1 = Comment(
        content="这是一级评论1",
        keyword="测试",
        user_name="用户1",
        user_home="https://x.com/user1",
        has_video=False,
        has_image=False,
        thread_id=thread_id,
        parent_comment_id=None,
        comment_level=1
    )
    
    comment2 = Comment(
        content="这是一级评论2",
        keyword="测试",
        user_name="用户2",
        user_home="https://x.com/user2",
        has_video=False,
        has_image=False,
        thread_id=thread_id,
        parent_comment_id=None,
        comment_level=1
    )
    
    # 插入一级评论
    comment1_id = data_manager.insert_comment(comment1)
    comment2_id = data_manager.insert_comment(comment2)
    print(f"插入一级评论，ID: {comment1_id}, {comment2_id}")
    
    # 创建二级评论（回复comment1）
    reply1_1 = Comment(
        content="这是对评论1的回复",
        keyword="测试",
        user_name="用户3",
        user_home="https://x.com/user3",
        has_video=False,
        has_image=False,
        thread_id=thread_id,
        parent_comment_id=comment1_id,
        comment_level=2
    )
    
    reply1_2 = Comment(
        content="这是对评论1的另一个回复",
        keyword="测试",
        user_name="用户4",
        user_home="https://x.com/user4",
        has_video=False,
        has_image=False,
        thread_id=thread_id,
        parent_comment_id=comment1_id,
        comment_level=2
    )
    
    # 插入二级评论
    reply1_1_id = data_manager.insert_comment(reply1_1)
    reply1_2_id = data_manager.insert_comment(reply1_2)
    print(f"插入二级评论，ID: {reply1_1_id}, {reply1_2_id}")
    
    # 创建三级评论（回复reply1_1）
    reply1_1_1 = Comment(
        content="这是对回复1.1的回复",
        keyword="测试",
        user_name="用户5",
        user_home="https://x.com/user5",
        has_video=False,
        has_image=False,
        thread_id=thread_id,
        parent_comment_id=reply1_1_id,
        comment_level=3
    )
    
    # 插入三级评论
    reply1_1_1_id = data_manager.insert_comment(reply1_1_1)
    print(f"插入三级评论，ID: {reply1_1_1_id}")
    
    # 测试输出格式
    print("\n测试输出格式:")
    result_keys, results = data_manager.get_output_data()
    print(f"输出字段: {result_keys}")
    
    for keyword, data_list in results.items():
        print(f"\n关键词: {keyword}")
        for row in data_list:
            print(f"  推文: {row[1][:50]}...")
            print(f"  评论: {row[2][:50]}...")
            print(f"  层级: {row[3]}")
            print(f"  地址: {row[4]}")
            print(f"  媒体: {row[5]}")
            print("  ---")
    
    print("测试完成！")

if __name__ == "__main__":
    test_nested_comments() 