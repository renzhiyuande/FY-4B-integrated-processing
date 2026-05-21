import os
import sys

# 不在这里导入Read模块，避免自动执行
# 改为在需要时动态导入
def show_menu():
    """显示功能菜单"""
    print("=" * 60)
    print("欢迎使用FY-4B卫星数据处理工具!")
    print("=" * 60)
    print("请选择要使用的功能:")
    print("1. HDF_L1级  数据处理")
    print("2. NC 产品 数据处理") 
    print("0. 退出程序")
    print("=" * 60)

def get_user_choice():
    """获取用户选择"""
    while True:
        choice = input("请输入选择 (0-2): ").strip()
        if choice in ['0', '1', '2']:
            return choice
        else:
            print("错误: 请输入有效的选择 (0-2)")

def main():
    """主程序"""
    while True:
        show_menu()
        choice = get_user_choice()
        
        if choice == '0':
            print("感谢使用，再见!")
            break
        
        # 执行对应的处理模块
        success = False
        try:
            if choice == '1':
                import Read_hdf_L1
                # 调用Read_hdf_L1模块的main函数
                Read_hdf_L1.main()
                success = True
            elif choice == '2':
                import Read_NC
                # 调用Read_NC模块的main函数
                Read_NC.main()
                success = True
        except Exception as e:
            print(f"\n处理过程中发生错误: {e}")
            success = False
        
        if choice != '0':
            if success:
                print("\n处理成功完成!")
            else:
                print("\n处理失败，请检查错误信息")
            
            # 询问是否继续
            continue_choice = input("\n是否继续使用其他功能? (y/n): ").strip().lower()
            if continue_choice != 'y':
                print("感谢使用，再见!")
                break

if __name__ == '__main__':
    main()
