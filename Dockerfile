#use the official lightweight python image
FROM python:3.10-slim

#set teh working directory in the container
WORKDIR /app

#copy the requirements or install directly for the prototype
RUN pip install --no-cache-dir streamlit pandas AWSIoTPythonSDK

#copy all the project files (including certificates and app.py) into the container
COPY . /app

#expose the default Streamlit port
EXPOSE 8501

#command to run the dashboard
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]