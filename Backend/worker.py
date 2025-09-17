from rq import Worker
import redis
import os 
from app import jobs

listen = ['default']
redis_url = os.getenv('REDISTOGO_URL', 'redis://localhost:6379')
conn = redis.from_url(redis_url)


if __name__ == '__main__':
    w = Worker(['default'], connection=conn)
    w.work()


#this is for testing, so that the redis worker can be started in it's own process/thread
def threaded_worker():
    w = Worker(['default'], connection=conn)
    w.work()