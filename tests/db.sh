psql -q -h /tmp -p 5544 -U postgres -c "drop database if exists s" -c "create database s"; psql -q -h /tmp -p 5544 -U postgres -c "drop role if exists anon" -c "drop role if exists authenticated" -c "drop role if exists service_role" 2>/dev/null
psql -q -h /tmp -p 5544 -U postgres -d s -v ON_ERROR_STOP=1 -f local.sql -f schema.sql && echo SCHEMA_OK
