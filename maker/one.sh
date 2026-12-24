set -e
python models.py $1
for n in $2; do python rec.py $1 $n-$n; done
