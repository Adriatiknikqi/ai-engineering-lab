from sqlalchemy import select

from database import SessionLocal
from company import Company
from role import Role
from user import User


companies = [
    {
        "name": "Northstar",
        "code": "company_a"
    },
    {
        "name": "Harborlight",
        "code": "company_b"
    }
]


roles = [
    {
        "name": "Administrator",
        "code": "admin"
    },
    {
        "name": "Human Resources",
        "code": "hr"
    },
    {
        "name": "Engineer",
        "code": "engineer"
    }
]


users = [
    {
        "full_name": "John Smith",
        "email": "john@northstar.example",
        "company_code": "company_a",
        "role_code": "admin"
    },
    {
        "full_name": "Sarah Johnson",
        "email": "sarah@northstar.example",
        "company_code": "company_a",
        "role_code": "hr"
    },
    {
        "full_name": "Michael Brown",
        "email": "michael@northstar.example",
        "company_code": "company_a",
        "role_code": "engineer"
    },
    {
        "full_name": "David Wilson",
        "email": "david@harborlight.example",
        "company_code": "company_b",
        "role_code": "admin"
    },
    {
        "full_name": "Emma Davis",
        "email": "emma@harborlight.example",
        "company_code": "company_b",
        "role_code": "hr"
    },
    {
        "full_name": "James Miller",
        "email": "james@harborlight.example",
        "company_code": "company_b",
        "role_code": "engineer"
    }
]


def seed_companies(session):

    for data in companies:

        existing_company = session.scalar(
            select(Company).where(
                Company.code == data["code"]
            )
        )

        if existing_company:
            continue

        company = Company(
            name=data["name"],
            code=data["code"]
        )

        session.add(company)

    session.flush()

    print("Companies prepared successfully!")


def seed_roles(session):

    for company_data in companies:

        company = session.scalars(
            select(Company).where(
                Company.code == company_data["code"]
            )
        ).one()

        for data in roles:

            existing_role = session.scalar(
                select(Role).where(
                    Role.company_id == company.id,
                    Role.code == data["code"]
                )
            )

            if existing_role:
                continue

            role = Role(
                company_id=company.id,
                name=data["name"],
                code=data["code"]
            )

            session.add(role)

    session.flush()

    print("Roles prepared successfully!")


def seed_users(session):

    for data in users:

        company = session.scalars(
            select(Company).where(
                Company.code == data["company_code"]
            )
        ).one()

        role = session.scalars(
            select(Role).where(
                Role.company_id == company.id,
                Role.code == data["role_code"]
            )
        ).one()

        existing_user = session.scalar(
            select(User).where(
                User.company_id == company.id,
                User.email == data["email"]
            )
        )

        if existing_user:
            continue

        user = User(
            company_id=company.id,
            role_id=role.id,
            full_name=data["full_name"],
            email=data["email"]
        )

        session.add(user)

    session.flush()

    print("Users prepared successfully!")


def main():

    with SessionLocal() as session:

        try:
            seed_companies(session)
            seed_roles(session)
            seed_users(session)

            session.commit()

            print("Database seeded successfully!")

        except Exception as error:
            session.rollback()
            print(f"Seeding failed: {error}")
            raise


if __name__ == "__main__":
    main()