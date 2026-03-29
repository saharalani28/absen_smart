"""
seed_data.py
Script untuk populate database dengan dummy data (untuk testing)
"""

from app import create_app
from models import db, User, Mahasiswa
import sys

def seed_data():
    """Populate database dengan data mahasiswa kelompok 6"""
    
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("SEEDING DATABASE WITH DUMMY DATA")
        print("=" * 60)
        
        # Data mahasiswa kelompok 6
        mahasiswa_data = [
            {
                'nim': '4243250013',
                'nama': 'Dinda Syafitri',
                'password': '4243250013'
            },
            {
                'nim': '4242550003',
                'nama': 'Frengki Alfredo Matondang',
                'password': '4242550003'
            },
            {
                'nim': '4242550006',
                'nama': 'Kayla Amelia Putri',
                'password': '4242550006'
            },
            {
                'nim': '4243250057',
                'nama': 'Sahara Lani Lestari',
                'password': '4243250057'
            }
        ]
        
        created_count = 0
        existing_count = 0
        
        for mhs_data in mahasiswa_data:
            # Check if already exists
            existing = User.query.filter_by(username=mhs_data['nim']).first()
            
            if existing:
                print(f"⚠ Skipping {mhs_data['nama']} - already exists")
                existing_count += 1
                continue
            
            # Create user
            user = User(
                username=mhs_data['nim'],
                nama=mhs_data['nama'],
                role='mahasiswa'
            )
            user.set_password(mhs_data['password'])
            
            db.session.add(user)
            db.session.flush()
            
            # Create mahasiswa record
            mahasiswa = Mahasiswa(
                user_id=user.id,
                nim=mhs_data['nim'],
                nama=mhs_data['nama']
            )
            
            db.session.add(mahasiswa)
            
            print(f"✓ Created: {mhs_data['nama']} (NIM: {mhs_data['nim']})")
            created_count += 1
        
        db.session.commit()
        
        print("\n" + "=" * 60)
        print(f"✓ SEEDING COMPLETED!")
        print(f"  Created: {created_count}")
        print(f"  Skipped: {existing_count}")
        print("=" * 60)
        
        print("\n📘 Login Credentials:")
        print("\nDosen:")
        print("  Username: dosen")
        print("  Password: dosen123")
        
        print("\nMahasiswa:")
        for mhs_data in mahasiswa_data:
            print(f"  Username: {mhs_data['nim']}")
            print(f"  Password: {mhs_data['password']}")
            print(f"  Nama: {mhs_data['nama']}\n")


if __name__ == '__main__':
    try:
        seed_data()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
