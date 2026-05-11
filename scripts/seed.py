import sys
from os.path import dirname, abspath

sys.path.insert(0, dirname(dirname(abspath(__file__))))

from datetime import datetime
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.models import User, Employee, Role


TEST_USERS = [
    {
        "username": "hr_admin",
        "password": "hr123456",
        "role": Role.HR,
        "name": "HR 管理员",
        "email": "hr@example.com",
        "department": "人力资源部",
        "position": "HR Manager",
        "employee_id": "EMP001"
    },
    {
        "username": "dept_manager",
        "password": "manager123",
        "role": Role.MANAGER,
        "name": "部门主管",
        "email": "manager@example.com",
        "department": "技术部",
        "position": "部门经理",
        "employee_id": "EMP002"
    },
    {
        "username": "it_admin",
        "password": "it123456",
        "role": Role.ADMIN_IT,
        "name": "IT 管理员",
        "email": "it.admin@example.com",
        "department": "IT部",
        "position": "IT 系统管理员",
        "employee_id": "EMP003"
    },
    {
        "username": "office_admin",
        "password": "office123",
        "role": Role.ADMIN_OFFICE,
        "name": "行政管理员",
        "email": "office@example.com",
        "department": "行政部",
        "position": "行政专员",
        "employee_id": "EMP004"
    },
    {
        "username": "auditor",
        "password": "audit123",
        "role": Role.AUDITOR,
        "name": "审计员",
        "email": "auditor@example.com",
        "department": "审计部",
        "position": "审计专员",
        "employee_id": "EMP005"
    }
]

TEST_EMPLOYEES = [
    {
        "username": "employee_zhang",
        "password": "emp123456",
        "role": Role.MANAGER,
        "name": "张三",
        "email": "zhangsan@example.com",
        "department": "技术部",
        "position": "高级开发工程师",
        "employee_id": "EMP201"
    },
    {
        "username": "employee_li",
        "password": "emp123456",
        "role": Role.MANAGER,
        "name": "李四",
        "email": "lisi@example.com",
        "department": "市场部",
        "position": "市场专员",
        "employee_id": "EMP202"
    },
    {
        "username": "employee_wang",
        "password": "emp123456",
        "role": Role.MANAGER,
        "name": "王五",
        "email": "wangwu@example.com",
        "department": "财务部",
        "position": "财务分析师",
        "employee_id": "EMP203"
    }
]


def create_user_and_employee(db: Session, user_data: dict, manager_id: int = None) -> User:
    existing_user = db.query(User).filter(
        User.username == user_data["username"]
    ).first()
    
    if existing_user:
        print(f"用户 {user_data['username']} 已存在，跳过...")
        return existing_user
    
    user = User(
        username=user_data["username"],
        hashed_password=get_password_hash(user_data["password"]),
        role=user_data["role"]
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    employee = Employee(
        user_id=user.id,
        name=user_data["name"],
        email=user_data["email"],
        department=user_data["department"],
        position=user_data["position"],
        employee_id=user_data["employee_id"],
        manager_id=manager_id
    )
    db.add(employee)
    db.commit()
    
    print(f"已创建用户: {user_data['username']} / {user_data['name']} (角色: {user_data['role'].value})")
    return user


def seed_database() -> None:
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("开始填充测试数据...")
        print("=" * 60)
        
        print("\n--- 创建功能账号 ---")
        users_created = {}
        for user_data in TEST_USERS:
            user = create_user_and_employee(db, user_data)
            users_created[user_data["username"]] = user
        
        dept_manager = users_created.get("dept_manager")
        
        print("\n--- 创建测试员工账号 ---")
        for employee_data in TEST_EMPLOYEES:
            create_user_and_employee(
                db, 
                employee_data, 
                manager_id=dept_manager.id if dept_manager else None
            )
        
        print("\n" + "=" * 60)
        print("测试数据填充完成！")
        print("=" * 60)
        
        print("\n可用的测试账号:")
        print("-" * 60)
        for user_data in TEST_USERS:
            print(f"  用户名: {user_data['username']:15} 密码: {user_data['password']:12} 角色: {user_data['role'].value}")
        
        print("\n测试员工账号 (主管: dept_manager):")
        print("-" * 60)
        for emp_data in TEST_EMPLOYEES:
            print(f"  员工ID: {emp_data['employee_id']:10} 姓名: {emp_data['name']:10} 部门: {emp_data['department']}")
        
        print("\n任务分配说明:")
        print("-" * 60)
        print("  - 主管交接任务: 分配给员工的直接主管 (dept_manager)")
        print("  - 行政资产任务: 分配给 office_admin")
        print("  - IT权限任务: 分配给 it_admin")
        
    except Exception as e:
        print(f"填充数据出错: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
