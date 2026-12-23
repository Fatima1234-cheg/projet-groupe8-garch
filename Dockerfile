FROM odoo:17.0

USER root

RUN pip3 install --no-cache-dir \
    arch==9.0.0 \
    pandas==2.3.3 \
    numpy==2.2.6 \
    scipy==1.15.3 \
    statsmodels==0.15.0 \
    matplotlib==3.10.9 \
    openpyxl==3.1.5 \
    tensorflow-cpu==2.21.0 \
    keras==3.12.4

USER odoo