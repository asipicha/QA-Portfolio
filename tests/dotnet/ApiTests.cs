using NUnit.Framework;
using RestSharp;

namespace QualityLab.Tests;

[TestFixture, NonParallelizable, Category("API")]
public class ApiTests : LabFixture
{
    [Test]
    public async Task API01_Health()
    {
        var r=await Send(Method.Get,"/health",authenticated:false);
        Code(r,200);
        Assert.That(Json(r).GetProperty("status").GetString(),Is.EqualTo("ok"));
    }
    [Test]
    public async Task API02_Register()
    {
        var r=await Send(Method.Post,"/api/auth/register",new{username="new_user",password=Password},false);
        Code(r,201);
        Assert.That(Json(r).GetProperty("username").GetString(),Is.EqualTo("new_user"));
        Assert.That(Json(r).TryGetProperty("password_hash",out _),Is.False);
    }
    [Test]
    public async Task API03_DuplicateUser()=>Code(await Send(Method.Post,"/api/auth/register",new{username=Username,password=Password},false),409);
    [Test]
    public async Task API04_InvalidRegistration()=>Code(await Send(Method.Post,"/api/auth/register",new{username="ab",password="short"},false),400);
    [Test]
    public async Task API05_Login()
    {
        var r=await Send(Method.Post,"/api/auth/login",new{username=Username,password=Password},false);
        Code(r,200);
        Assert.That(Json(r).GetProperty("token").GetString()!.Length,Is.GreaterThanOrEqualTo(32));
    }
    [Test]
    public async Task API06_WrongPassword()=>Code(await Send(Method.Post,"/api/auth/login",new{username=Username,password="incorrect"},false),401);
    [Test]
    public async Task API07_Unauthorized()=>Code(await Send(Method.Get,"/api/tasks",authenticated:true,token:"invalid-token"),401);
    [Test]
    public async Task API08_Logout()
    {
        Code(await Send(Method.Post,"/api/auth/logout",new{}),200);
        Code(await Send(Method.Get,"/api/me"),401);
    }
    [Test]
    public async Task API09_Profile()
    {
        var r=await Send(Method.Get,"/api/me");
        Code(r,200);
        Assert.That(Json(r).GetProperty("username").GetString(),Is.EqualTo(Username));
        Assert.That(Json(r).TryGetProperty("password_hash",out _),Is.False);
    }
    [Test]
    public async Task API10_Catalog()
    {
        var r=await Send(Method.Get,"/api/products");
        Code(r,200);
        Assert.That(Json(r).GetArrayLength(),Is.EqualTo(5));
        Assert.That(Json(r).EnumerateArray().All(x=>x.GetProperty("price_cents").GetInt32()>0),Is.True);
    }
    [Test]
    public async Task API11_Sort()
    {
        var r=await Send(Method.Get,"/api/products?sort=price_desc");
        Code(r,200);
        var values=Json(r).EnumerateArray().Select(x=>x.GetProperty("price_cents").GetInt32()).ToArray();
        Assert.That(values,Has.Length.EqualTo(5));
        Assert.That(values,Is.EqualTo(values.OrderByDescending(x=>x)));
    }
    [Test]
    public async Task API12_Search()
    {
        var r=await Send(Method.Get,"/api/products?q=MUG");
        Code(r,200);
        Assert.That(Json(r).EnumerateArray().Select(x=>x.GetProperty("name").GetString()),Is.EqualTo(new[]{"Travel Mug"}));
    }
    [Test]
    public async Task API13_InvalidSort()=>Code(await Send(Method.Get,"/api/products?sort=unexpected"),400);
    [Test]
    public async Task API14_CartUpsert()
    {
        await Cart(2);
        await Cart(3);
        var r=await Send(Method.Get,"/api/cart");
        Code(r,200);
        var j=Json(r);
        Assert.That(j.GetProperty("count").GetInt32(),Is.EqualTo(3));
        Assert.That(j.GetProperty("total_cents").GetInt32(),Is.EqualTo(1797));
        Assert.That(j.GetProperty("items").GetArrayLength(),Is.EqualTo(1));
    }
    [Test]
    public async Task API15_BadQuantity()=>Code(await Send(Method.Put,"/api/cart/2",new{quantity=0}),400);
    [Test]
    public async Task API16_MissingProduct()=>Code(await Send(Method.Put,"/api/cart/999",new{quantity=1}),404);
    [Test]
    public async Task API17_RemoveCart()
    {
        await Cart();
        Code(await Send(Method.Delete,"/api/cart/2"),200);
        var r=await Send(Method.Get,"/api/cart");
        Code(r,200);
        Assert.That(Json(r).GetProperty("count").GetInt32(),Is.Zero);
    }
    [Test]
    public async Task API18_EmptyCheckout()=>Code(await Send(Method.Post,"/api/orders",new{customer="QA",postal_code="6000"}),400);
    [Test]
    public async Task API19_Checkout()
    {
        await Cart(2);
        var r=await Send(Method.Post,"/api/orders",new{customer="QA",postal_code="6000"});
        Code(r,201);
        var j=Json(r);
        Assert.That(j.GetProperty("total_cents").GetInt32(),Is.EqualTo(1198));
        var cart=await Send(Method.Get,"/api/cart");
        Code(cart,200);
        Assert.That(Json(cart).GetProperty("count").GetInt32(),Is.Zero);
        var orders=await Send(Method.Get,"/api/orders");
        Code(orders,200);
        Assert.That(Json(orders)[0].GetProperty("id").GetInt32(),Is.EqualTo(j.GetProperty("id").GetInt32()));
    }
    [Test]
    public async Task API20_CreateTask()
    {
        var r=await Send(Method.Post,"/api/tasks",new{title="Review",description="Notes",priority="high"});
        Code(r,201);
        var j=Json(r);
        Assert.That(j.GetProperty("title").GetString(),Is.EqualTo("Review"));
        Assert.That(j.GetProperty("status").GetString(),Is.EqualTo("open"));
        Assert.That(j.GetProperty("priority").GetString(),Is.EqualTo("high"));
    }
    [Test]
    public async Task API21_GetTask()
    {
        var id=await TaskId("Review");
        var r=await Send(Method.Get,$"/api/tasks/{id}");
        Code(r,200);
        Assert.That(Json(r).GetProperty("title").GetString(),Is.EqualTo("Review"));
    }
    [Test]
    public async Task API22_EditTask()
    {
        var id=await TaskId("Old");
        var r=await Send(Method.Put,$"/api/tasks/{id}",new{title="New",status="done"});
        Code(r,200);
        Assert.That(Json(r).GetProperty("title").GetString(),Is.EqualTo("New"));
        Assert.That(Json(r).GetProperty("status").GetString(),Is.EqualTo("done"));
    }
    [Test]
    public async Task API23_DeleteTask()
    {
        var id=await TaskId("Remove");
        Code(await Send(Method.Delete,$"/api/tasks/{id}"),200);
        Code(await Send(Method.Get,$"/api/tasks/{id}"),404);
    }
    [Test]
    public async Task API24_InvalidTask()=>Code(await Send(Method.Post,"/api/tasks",new{title="   "}),400);
    [Test]
    public async Task API25_OwnerIsolation()
    {
        var id=await TaskId("Private");
        Code(await Send(Method.Post,"/api/auth/register",new{username="other_user",password=Password},false),201);
        var login=await Send(Method.Post,"/api/auth/login",new{username="other_user",password=Password},false);
        Code(login,200);
        var token=Json(login).GetProperty("token").GetString();
        Code(await Send(Method.Get,$"/api/tasks/{id}",token:token),404);
        Code(await Send(Method.Put,$"/api/tasks/{id}",new{title="Changed"},token:token),404);
        Code(await Send(Method.Delete,$"/api/tasks/{id}",token:token),404);
        var own=await Send(Method.Get,$"/api/tasks/{id}");
        Code(own,200);
        Assert.That(Json(own).GetProperty("title").GetString(),Is.EqualTo("Private"));
    }
}
