from flask import Flask, request, jsonify, render_template
from celery import Celery
import time

app = Flask(__name__)

app.config['CELERY_BROKER_URL'] = 'redis://redis:6379/0'
app.config['CELERY_RESULT_BACKEND'] = 'redis://redis:6379/0'

celery = Celery(app.name, broker=app.config['CELERY_BROKER_URL'])
celery.conf.update(app.config)

# ---------------- Background Task ---------------- #
@celery.task(bind=True, max_retries=3)
def process_data(self, data):
    try:
        time.sleep(5)  # simulate long processing
        result = f"✅ Processed successfully: {data}"
        return result
    except Exception as e:
        raise self.retry(exc=e, countdown=10)

# ---------------- Flask Routes ---------------- #
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/enqueue', methods=['POST'])
def enqueue_task():
    data = request.form.get('data')
    task = process_data.delay(data)
    return jsonify({'task_id': task.id, 'status': 'Task enqueued'})

@app.route('/status/<task_id>')
def get_status(task_id):
    task = process_data.AsyncResult(task_id)
    if task.state == 'PENDING':
        response = {'state': 'Pending'}
    elif task.state == 'SUCCESS':
        response = {'state': 'Completed', 'result': task.result}
    elif task.state == 'FAILURE':
        response = {'state': 'Failed', 'error': str(task.info)}
    else:
        response = {'state': task.state}
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True)
