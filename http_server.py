import http.server
import ssl
import logging, json, time, msgpack, base64, os
from urllib.parse import urlparse, parse_qs

old_path_map = {
}

urlpath_filepath = [
    ['/futures_rewritten/p1',            'futures_rewritten_p1',              '光暗未来绝境战 P1'          ],
    ['/futures_rewritten/p2',            'futures_rewritten_p2',              '光暗未来绝境战 P2'          ],
    ['/futures_rewritten/p25',           'futures_rewritten_p25',             '光暗未来绝境战 P2.5'        ],
    ['/futures_rewritten/p3',            'futures_rewritten_p3',              '光暗未来绝境战 P3'          ],
    ['/futures_rewritten/p4',            'futures_rewritten_p4',              '光暗未来绝境战 P4'          ],
    ['/futures_rewritten/p5',            'futures_rewritten_p5',              '光暗未来绝境战 P5'          ],
]
urlpath_filepath_map = {k1: k2 for (k1,k2,k3) in urlpath_filepath}


# 创建请求处理类
class MyHandler(http.server.SimpleHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        client_ip = self.client_address[0]
        client_address = os.popen('curl -s http://www.inte.net/tool/ip/api.ashx?ip={}'.format(client_ip)).read().strip()
        logging.info('from ip {} {}'.format(client_ip, client_address))

        parsed_url = urlparse(self.path)
        req_time = time.time()
        host = self.headers.get('Host')
        path = parsed_url.path  # 获取路径部分
        query = parsed_url.query  # 获取查询参数部分
        query_params = parse_qs(query)  # 解析查询参数为字典
        logging.debug ('recv https req on host:{}, path: {}, query: {}'.format(host, path, query))
        response_text = ''
        path = old_path_map.get(path, path)
        if path in urlpath_filepath_map:
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            response_text = open(urlpath_filepath_map[path], 'r').read()
        elif path == "/futures_rewritten":
            self.send_header('Content-type', 'text/html; charset=utf-8')
            response_text += """
<html>
<head><title>起床打本!</title></head>
<body>
            """
            for sub_path, _, name in urlpath_filepath:
                full_path = 'https://{}{}'.format(host, sub_path)
                response_text += """
{}  <a href="{}">链接</a><br>
                """.format(name, full_path)

            response_text += """
数据来自 https://xivpf.littlenightmare.top
            """

            response_text += """
<body>
</html>
            """


        #self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(response_text.encode('utf-8'))  # 使用 UTF-8 编码



if __name__ == '__main__':
    logging.basicConfig(
        level=logging.DEBUG,  # 设置日志级别
        format='%(asctime)s - %(levelname)s - %(message)s',  # 日志输出格式
    )

    HOST = '0.0.0.0'
    PORT = 443
    httpd = http.server.HTTPServer((HOST, PORT), MyHandler)
    logging.info('service start')
    # openssl req -new -x509 -days 365 -nodes -out server.crt -keyout server.key
    httpd.socket = ssl.wrap_socket(httpd.socket,certfile='../momentoftruth.site_nginx/momentoftruth.site_bundle.crt', keyfile='../momentoftruth.site_nginx/momentoftruth.site.key', server_side=True)
    logging.info("HTTPS server running on https://{}:{}".format(HOST, PORT))
    httpd.serve_forever()
