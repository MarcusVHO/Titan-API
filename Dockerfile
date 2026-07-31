
FROM python:3
COPY requirements.txt .

RUN apt-get update && apt-get install -y tzdata

ENV TZ=America/Sao_Paulo
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

RUN pip install -r requirements.txt

EXPOSE 25566

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "25566"]
