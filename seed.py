from sqlalchemy import select

from database import SessionLocal
from company import Company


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


def seed_companies():
    with SessionLocal() as session:
        try:
            for data in companies:

                existing_company = session.scalar(
                    select(Company).where(
                        Company.code == data["code"]
                    )
                )

                if existing_company:
                    print(f"Already exists: {data['name']}")
                    continue

                company = Company(
                    name=data["name"],
                    code=data["code"]
                )

                session.add(company)

            session.commit()

            print("Database seeded successfully!")

        except Exception as error:
            session.rollback()
            print(f"Seeding failed: {error}")
            raise


if __name__ == "__main__":
    seed_companies()