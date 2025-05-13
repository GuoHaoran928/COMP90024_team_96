打包日志：
kubectl logs -n fission buildermgr-786556886-2nl74 
执行日志：
kubectl logs -n fission executor-76c4c5b8f6-b2b4l

删除：
fission fn delete --name extract-all-tags-fn
fission pkg delete --name extract-all-tags-pkg

压缩
cd extract_all_tags                         
zip -r extract-all-tags.zip . -x "*.DS_Store" "__pycache__/*" "*.pyc"
mv extract-all-tags.zip ../               
cd ..  

创建
fission package create --sourcearchive ./extract-all-tags.zip  --env python39x --name extract-all-tags-pkg --buildcmd './build.sh'

fission fn create --name extract-all-tags-fn --pkg extract-all-tags-pkg --env python39x --entrypoint "extract_all_tag.main"  --fntimeout 600