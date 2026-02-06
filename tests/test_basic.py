import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_import():
    """测试模块导入"""
    try:
        from directory_migration_tool import DirectoryMigrationTool
        print("模块导入成功")
        return True
    except Exception as e:
        print(f"模块导入失败: {str(e)}")
        return False

def test_path_validation():
    """测试路径验证"""
    try:
        # 测试当前目录是否存在
        current_dir = os.getcwd()
        if os.path.exists(current_dir):
            print(f"路径验证成功: {current_dir}")
            return True
        else:
            print("路径验证失败")
            return False
    except Exception as e:
        print(f"路径验证错误: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始测试...")
    test_import()
    test_path_validation()
    print("测试完成")
