let BASE_URL = "";
if(process.env.NODE_ENV === "development"){
	BASE_URL = "http://127.0.0.1:8000";
}else{
	BASE_URL = "https://www.baidu.com";
}

const request = (url, options) => {
	const token = uni.getStorageSync("token");
	return new Promise((resolve, reject) => {
		uni.request({
			url: BASE_URL + url,
			header: {
				"content-type": "application/json",
				"authorization": "Bearer " + token
			},
			...options,
			success: (res) => {
				const {statusCode, data} = res;
				if(statusCode >= 200 && statusCode < 300){
					resolve(data);
				}else{
					// 提取后端错误信息（detail 可能是字符串，也可能是 FastAPI 422 校验错误的数组）
					let detail = data && data.detail;
					let msg = "请求失败";
					if(typeof detail === "string"){
						msg = detail;
					}else if(Array.isArray(detail) && detail.length > 0){
						msg = detail.map((item) => item.msg || JSON.stringify(item)).join("；");
					}
					const error = new Error(msg);
					error.statusCode = statusCode;
					error.data = data;
					reject(error);
				}
			},
			fail: (err) => {
				reject(new Error("服务器请求失败！"));
			}
		})
	})
}

const get = (url, data) => {
	let options = {data, method: 'GET'};
	return request(url, options);
}

const post = (url, data) => {
	let options = {data, method: "POST"};
	return request(url, options);
}

const generateName = (data) => {
	const url = "/name/"
	return post(url, data);
}

const login = (data) => {
	let url = "/auth/login";
	return post(url, {email: data.email, password: data.password});
}

const register = (data) => {
	let url = "/auth/register";
	return post(url, data);
}

const getEmailCode = (email) => {
	let url = "/auth/code"
	return get(url, {email});
}

export default {
	request,
	get,
	post,
	login,
	register,
	getEmailCode,
	generateName
}
