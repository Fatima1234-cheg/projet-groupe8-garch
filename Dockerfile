FROM odoo:17.0

USER root

RUN pip3 install --no-cache-dir \
    arch pandas numpy scipy statsmodels matplotlib \
    tensorflow-cpu==2.21.0

USER odoo