from decouple import config

class DatabaseConfig:

    @classmethod
    def get_database_config(cls):
        return {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME'),
            'USER': config('DB_USER'),
            'PASSWORD': config('DB_PASSWORD'),
            'HOST': config('DB_HOST'),
            'PORT': config('DB_PORT'),
            'OPTIONS': {
                'connect_timeout': 20,
            },
        }

